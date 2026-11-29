"""The only file that talks to model providers (Gemini API and Groq). To add another, extend `_call`."""
import hashlib
import json
import logging
import os
import re
import time
from functools import lru_cache
from typing import NamedTuple

import httpx
from pydantic import BaseModel

from ..database import storage

log = logging.getLogger("uvicorn.error")  # prints in the backend terminal
TIMEOUT_S = 40
COOLDOWN_S = 120
SINGLE_MODEL_TRIES = 4  # with no backup model, a busy one is asked again
RETRY_WAIT_S = 2
MAX_WAIT_S = 45  # longest wait when a rate limit says when to come back
# 403/404: model not available to this key. The rest: busy, rate limited or server trouble.
TRY_NEXT = {403, 404, 408, 429, 500, 502, 503, 504}
_cooling: dict[str, float] = {}
GROQ = "groq:"  # marks a Groq model in the fallback chain
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_DEFAULT = "openai/gpt-oss-120b,openai/gpt-oss-20b,qwen/qwen3.8-27b"
GROQ_MAX_OUTPUT = 2500  # free plan allows 8,000 tokens per minute, so leave room for the prompt


class LLMError(RuntimeError):
    pass


class Busy(LLMError):
    """This model cannot answer now; another one may."""


class Reply(NamedTuple):
    value: BaseModel
    tokens: int
    cached: bool
    key: str
    model: str


def model(fast: bool = False) -> str:
    if fast:
        return os.getenv("GEMINI_FAST_MODEL") or "gemini-3.5-flash-lite"
    return os.getenv("GEMINI_MODEL") or "gemini-4-hydrogen"


def chain(fast: bool = False) -> list[str]:
    """Models to try in order. A model that just failed moves to the back for a short while."""
    backups = os.getenv("GEMINI_FALLBACK_MODELS", "gemini-3.8-flash,gemini-3.5-flash-lite").split(",")
    order = [model(fast), *backups]
    if os.getenv("GROQ_API_KEY"):  # Groq models come after the Gemini API ones
        groq = os.getenv("GROQ_MODELS", GROQ_DEFAULT).split(",")
        order += [GROQ + m.strip() for m in groq if m.strip()]
    order = list(dict.fromkeys(m.strip() for m in order if m.strip()))
    return sorted(order, key=lambda m: _cooling.get(m, 0) > time.monotonic())


def cache_enabled() -> bool:
    return os.getenv("CACHE_ENABLED", "true").lower() != "false"


def cache_ttl() -> float:
    return float(os.getenv("CACHE_TTL_HOURS") or 12) * 3600


def digest(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


@lru_cache(maxsize=1)
def _client(api_key: str):
    from google import genai

    # one attempt per model: switching model beats waiting on a busy one
    return genai.Client(api_key=api_key, http_options={"timeout": TIMEOUT_S * 1000, "retry_options": {"attempts": 1}})


def _strict(node):
    """Groq strict mode needs `additionalProperties: false` on every object."""
    if isinstance(node, dict):
        closed = {"additionalProperties": False} if "properties" in node else {}
        return {**{key: _strict(value) for key, value in node.items()}, **closed}
    return [_strict(item) for item in node] if isinstance(node, list) else node


def _call_groq(model_id: str, system: str, prompt: str, schema: dict, thinking: str) -> tuple[str, int]:
    name = model_id.removeprefix(GROQ)
    body = {
        "model": name,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": schema.get("title", "reply"), "strict": True, "schema": _strict(schema)}},
        "max_completion_tokens": GROQ_MAX_OUTPUT,
    }
    if name.startswith("openai/gpt-oss"):
        body |= {"reasoning_effort": thinking if thinking in ("low", "medium", "high") else "low",
                 "include_reasoning": False}
    elif name.startswith("qwen/"):
        body |= {"reasoning_effort": "none", "reasoning_format": "hidden"}
    try:
        response = httpx.post(GROQ_URL, json=body, timeout=TIMEOUT_S,
                              headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}"})
    except httpx.HTTPError as err:
        raise Busy(f"{model_id}: {type(err).__name__}") from err
    if response.status_code == 401:
        raise LLMError("Groq rejected the key. Check GROQ_API_KEY in backend/.env.")
    if response.status_code != 200:  # rate limit, request too large, overload, invalid reply: try the next model
        raise Busy(f"{model_id}: {response.status_code}") from RuntimeError(response.text[:300])
    data = response.json()
    return data["choices"][0]["message"]["content"] or "", (data.get("usage") or {}).get("total_tokens", 0)


def _call(model_id: str, system: str, prompt: str, schema: dict, thinking: str) -> tuple[str, int]:
    if model_id.startswith(GROQ):
        return _call_groq(model_id, system, prompt, schema, thinking)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise LLMError("GEMINI_API_KEY is not set. Add it to backend/.env and restart the backend.")
    settings = {"thinking_level": thinking}
    if model_id.startswith("gemma"):
        # Gemma rejects "low" and "medium". The output cap stops a reply that never ends.
        settings = {"thinking_level": "minimal", "max_output_tokens": 4000}
    try:
        reply = _client(api_key).interactions.create(
            model=model_id,
            system_instruction=system,
            input=prompt,
            response_format={"type": "text", "mime_type": "application/json", "schema": schema},
            generation_config=settings,
            store=False,
            timeout=TIMEOUT_S,
        )
    except Exception as err:  # SDK error classes differ per failure
        status = getattr(err, "status_code", None)
        if status is None or status in TRY_NEXT:  # no status: timeout or network
            raise Busy(f"{model_id}: {status or type(err).__name__}") from err
        raise LLMError(f"Gemini request failed ({model_id}): {str(err)[:300]}") from err
    usage = reply.usage
    return reply.output_text, (usage.total_tokens or 0) if usage else 0


def generate(system: str, prompt: str, out: type[BaseModel], *, fast: bool = False, thinking: str = "low",
             use_cache: bool = True) -> Reply:
    schema = out.model_json_schema()
    key = digest(model(fast), system, prompt, schema, thinking)
    if use_cache and cache_enabled():
        hit = storage.get("llm", key, cache_ttl())
        if hit:
            log.info("LLM %s: reply from cache (%s)", out.__name__, hit["model"])
            return Reply(out.model_validate_json(hit["text"]), 0, True, key, hit["model"])
    failures, cause = [], ""
    order = chain(fast)
    if len(order) == 1:
        order *= SINGLE_MODEL_TRIES
    for attempt, model_id in enumerate(order):
        if attempt and model_id == order[attempt - 1]:
            hint = re.search(r"retry in (\d+)s", cause)  # sent with rate limit errors
            time.sleep(min(int(hint[1]) + 1, MAX_WAIT_S) if hint else RETRY_WAIT_S)
        log.info("LLM %s: calling %s", out.__name__, model_id)
        start = time.monotonic()
        try:
            text, tokens = _call(model_id, system, prompt, schema, thinking)
            parsed = out.model_validate_json(text)
        except Busy as err:
            cause = str(err.__cause__)
            log.warning("LLM %s: FAILED %s after %.1fs | %s", out.__name__, err, time.monotonic() - start,
                        str(err.__cause__)[:200])
            _cooling[model_id] = time.monotonic() + COOLDOWN_S
            no_quota = "limit: 0 " in str(err.__cause__)
            failures.append(f"{err}, your plan has no quota for this model" if no_quota else str(err))
            continue
        except LLMError as err:
            log.error("LLM %s: FAILED %s", out.__name__, err)
            raise
        except ValueError:
            log.warning("LLM %s: FAILED %s sent an unreadable reply", out.__name__, model_id)
            failures.append(f"{model_id}: unreadable reply")
            continue
        log.info("LLM %s: OK %s in %.1fs, %d tokens", out.__name__, model_id, time.monotonic() - start, tokens)
        if cache_enabled():
            with storage.app_db() as conn:
                storage.put(conn, "llm", key, {"text": text, "model": model_id})
        return Reply(parsed, tokens, False, key, model_id)
    reasons = "; ".join(dict.fromkeys(failures))
    raise LLMError(f"The model is busy or rate limited. Wait a minute and try again. ({reasons})")


def forget(key: str) -> None:
    storage.delete("llm", key)


if __name__ == "__main__":  # check every model in the fallback chain:  python -m app.services.llm
    class Ping(BaseModel):
        reply: str

    for model_id in dict.fromkeys([*chain(), *chain(True)]):
        start = time.monotonic()
        try:
            text, tokens = _call(model_id, "Answer in one word.", "Say OK.", Ping.model_json_schema(), "low")
            print(f"OK    {model_id}  {time.monotonic() - start:.1f}s  {tokens} tokens  {text}")
        except LLMError as err:
            print(f"FAIL  {model_id}  {time.monotonic() - start:.1f}s  {str(err.__cause__ or err)[:300]}")
