"""Offline check, no API key needed:  python -m unittest -v
The model is replaced by canned replies. Database, PDFs, SQL guard, agent graph, memory, cache and API are real.
"""
import json
import os
import sqlite3
import tempfile
import unittest
from unittest import mock

TEMP = tempfile.TemporaryDirectory()
os.environ["DATA_DIR"] = TEMP.name
os.environ["CACHE_ENABLED"] = "true"
# fixed model names, so the tests do not depend on what backend/.env says
os.environ.update(GEMINI_MODEL="main-model", GEMINI_FAST_MODEL="fast-model", GEMINI_FALLBACK_MODELS="backup-model",
                  OPENAI_API_KEY="", NVIDIA_API_KEY="", GROQ_API_KEY="", OPENROUTER_API_KEY="")
# never the real database from backend/.env. TEST_DATABASE_URL runs the tests on a throwaway Postgres.
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", "")

import httpx  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from app import config  # noqa: E402
from app.agents.schemas import Draft  # noqa: E402
from app.database import seed, storage  # noqa: E402
from app.main import app  # noqa: E402
from app.services import answer_builder, documents, llm, sql_tool  # noqa: E402

PRODUCTION_SQL = (
    "SELECT line_name, SUM(planned_qty) AS plan, SUM(actual_qty) AS actual FROM v_production "
    "WHERE order_date = date('now','localtime') GROUP BY line_name ORDER BY line_name"
)
NO_FOCUS = {"line": "", "part": "", "customer": "", "period": ""}


class FakeModel:
    def __init__(self, intent="data", queries=None, verdicts=None, summary="Line 2 made 318 of 400 units.",
                 standalone="", focus=None, refs=(), busy=(), no_chart=False):
        self.intent, self.summary, self.standalone, self.refs, self.busy = intent, summary, standalone, list(refs), busy
        self.focus = {**NO_FOCUS, **(focus or {})}
        self.no_chart = no_chart
        self.queries = queries or [[PRODUCTION_SQL]]
        self.verdicts = verdicts or [True]
        self.calls, self.prompts = [], []

    def __call__(self, model_id, system, prompt, schema, thinking):
        if model_id in self.busy:
            raise llm.Busy(f"{model_id}: 503")
        kind = schema["title"]
        nth = self.calls.count(kind)
        self.calls.append(kind)
        self.prompts.append((kind, system, prompt))
        reply = {
            "Route": {"intent": self.intent, "use_documents": False, "standalone_question": self.standalone,
                      "search_query": "die changeover safety checks LOTO", "reason": "r",
                      "reply": "Which line do you mean?" if self.intent == "quick" else "", "focus": self.focus},
            "SqlPlan": {"reason": "r", "queries": self.queries[min(nth, len(self.queries) - 1)]},
            "Verdict": {"passed": self.verdicts[min(nth, len(self.verdicts) - 1)], "reason": "r", "feedback": "fix"},
            "Insight": {"findings": ["Line 2 is behind plan."], "impact": "Shipments may slip.",
                        "actions": ["Check the Line 2 die."], "used_refs": ["R1"]},
            "Draft": {
                "summary": self.summary, "highlight": "318 of 400", "kpis": [],
                "chart": None if self.intent == "knowledge" or self.no_chart else
                         {"type": "bar", "title": "Units", "query": 0, "label_column": "line_name",
                          "value_columns": ["plan", "actual"], "highlight_label": "Line 2"},
                "table": None, "used_refs": self.refs, "remember": ["Line 2 is behind plan."],
            },
        }[kind]
        return json.dumps(reply), 100


class BackendTest(unittest.TestCase):
    def setUp(self):
        for name in ("shopfloor.db", "app.db"):
            (config.data_dir() / name).unlink(missing_ok=True)
        if os.environ["DATABASE_URL"]:
            with storage.app_db() as conn:
                storage.execute(conn, "DELETE FROM docs ")
        llm._cooling.clear()
        seed.ensure_seeded()
        self.client = TestClient(app)

    def ask(self, fake, question="How is production today?", **body):
        with mock.patch.object(llm, "_call", fake):
            response = self.client.post("/api/ask", json={"question": question, **body})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        return data["chat"], self.client.get(f"/api/runs/{data['runId']}").json()

    def steps(self, run, status):
        return [e["agent"] for e in run["events"] if e["status"] == status]

    def test_database_is_linked_and_seeded(self):
        conn = sqlite3.connect(config.plant_db())
        self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        conn.close()
        one = lambda sql: sql_tool.run_sql(sql)["rows"][0]
        self.assertEqual(one("SELECT SUM(planned_qty), SUM(actual_qty) FROM v_production "
                             "WHERE order_date = date('now','localtime')"), [1200, 1068])
        for start, end, expected in [(-6, 0, [8020, 286]), (-13, -7, [8087, 154])]:
            self.assertEqual(one(
                "SELECT SUM(inspected_qty), SUM(rejected_qty) FROM v_quality WHERE inspected_date BETWEEN "
                f"date('now','localtime','{start} days') AND date('now','localtime','{end} days')"), expected)
        self.assertEqual(one("SELECT COUNT(*) FROM v_part_coverage WHERE on_hand_qty < safety_stock_qty"), [4])
        self.assertEqual(one("SELECT COUNT(*) FROM v_shipments"), [16])

    def test_sql_guard(self):
        for bad in ["DELETE FROM production_log", "DROP TABLE production_log", "PRAGMA writable_schema=1",
                    "ATTACH DATABASE 'x.db' AS x", "SELECT 1; DELETE FROM production_log",
                    "WITH RECURSIVE c(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM c) SELECT SUM(n) FROM c"]:
            self.assertIsNotNone(sql_tool.run_sql(bad, timeout_s=0.2)["error"], bad)
        ok = sql_tool.run_sql("SELECT line_name FROM v_production")
        self.assertEqual((ok["error"], len(ok["rows"])), (None, 50))
        self.assertIn("work_orders", ok["tables"])

    def test_totals_are_computed_by_code(self):
        result = sql_tool.run_sql("SELECT reason_name, machine_name, minutes FROM v_downtime "
                                  "WHERE line_name = 'Line 2' AND event_date = date('now','localtime')")
        self.assertIn("reason_name = Die changeover: 2 rows, minutes 38", answer_builder.totals(result))
        self.assertEqual(answer_builder.totals(sql_tool.run_sql("SELECT actual_qty FROM production_log")), [])  # capped

    def test_document_sections_and_pages(self):
        found = {(c["file"], c["section"], c["page"]) for c in documents.search("die changeover safety checks")}
        self.assertIn(("SOP-PR-12_Die_Changeover.pdf", "2. Mandatory safety checks", 1), found)
        path = next(p for p in documents.files() if "PR-12" in p.name)
        self.assertEqual([c["page"] for c in documents.parse(path)[1]], [1, 1, 1, 2, 2])

    def test_data_run_then_cache(self):
        fake = FakeModel()
        chat, run = self.ask(fake)
        answer = chat["turns"][0]["answer"]
        self.assertTrue(answer["verified"])
        self.assertIn("Source: work_orders", answer["sources"])
        self.assertEqual(answer["chart"]["series"][1]["values"], [398, 318, 352])
        self.assertEqual(answer["chart"]["highlightIndex"], 1)
        self.assertEqual([r["agent"] for r in answer["reasoning"]], ["supervisor", "data", "verifier", "writer"])
        self.assertEqual((run["status"], run["llmCalls"], run["tokens"]), ("passed", 4, 400))
        self.assertEqual(set(self.steps(run, "skipped")), {"assistant", "knowledge", "business"})
        for agent in ("supervisor", "data", "verifier", "writer"):
            states = [e["status"] for e in run["events"] if e["agent"] == agent]
            self.assertEqual(states, ["running", "done"], agent)

        _, again = self.ask(fake, question="how is PRODUCTION today")
        self.assertEqual((again["llmCalls"], again["tokens"], len(fake.calls)), (0, 0, 4))

    def test_documents_answer_cites_real_sections(self):
        fake = FakeModel(intent="knowledge", summary="Isolate the press before the die change.",
                         refs=["R1", "R99"])
        chat, run = self.ask(fake, question="What are the die changeover safety checks?")
        answer = chat["turns"][0]["answer"]
        self.assertEqual(fake.calls, ["Route", "Draft"])  # no model check for document answers
        self.assertEqual([r["id"] for r in answer["references"]], ["R1"])
        ref = answer["references"][0]
        self.assertEqual(ref["url"], f"/api/documents/{ref['file']}#page={ref['page']}")
        self.assertTrue(ref["section"] and ref["excerpt"])
        self.assertTrue(answer["verified"])

    def test_table_numbering_is_not_an_invented_number(self):
        def with_table(rows):
            fake = FakeModel(intent="knowledge", summary="Isolate the press.", refs=["R1"])

            def call(*args):
                text, tokens = fake(*args)
                reply = json.loads(text)
                if "summary" in reply:
                    reply["table"] = {"source": "document", "query": 0, "columns": [], "headers": ["No", "Step"],
                                      "rows": rows}
                return json.dumps(reply), tokens

            return call

        steps = [[str(n), "Check the clamp"] for n in range(1, 10)]
        for rows in (steps, [["77"]]):  # numbered steps; a broken table that is never shown
            chat, run = self.ask(with_table(rows), question=f"Die change safety checks {len(rows)}?")
            self.assertEqual((run["groundedPct"], chat["turns"][0]["answer"]["verified"]), (100, True))

    def test_analysis_uses_business_agent(self):
        fake = FakeModel(intent="analysis")
        chat, run = self.ask(fake, question="Why is Line 2 behind and what should we do?")
        answer = chat["turns"][0]["answer"]
        self.assertEqual(fake.calls, ["Route", "SqlPlan", "Verdict", "Insight", "Draft"])
        self.assertEqual(answer["analysis"]["actions"], ["Check the Line 2 die."])
        self.assertIn("business", [r["agent"] for r in answer["reasoning"]])
        self.assertTrue(answer["references"])
        self.assertIn("Business: Demo Plant 1", dict((k, s) for k, s, _ in fake.prompts)["Insight"])
        self.assertTrue(answer["verified"], run["events"][-1])

    def test_small_talk_is_cheap_and_keeps_state(self):
        fake = FakeModel()
        chat, run = self.ask(fake, question="Hello!")
        self.assertEqual((fake.calls, run["llmCalls"], run["status"]), ([], 0, "passed"))
        self.assertEqual(chat["turns"][0]["answer"]["kind"], "quick")
        quick = FakeModel(intent="quick")
        chat, run = self.ask(quick, question="Can you check it?", chatId=chat["id"])
        self.assertEqual((quick.calls, run["status"], run["agentsUsed"]),
                         (["Route"], "passed", ["supervisor", "assistant"]))
        self.assertEqual(chat["turns"][1]["answer"]["summary"], "Which line do you mean?")
        self.assertNotIn("understoodAs", chat["turns"][1]["answer"])
        chat, run = self.ask(FakeModel(), question="thanks", chatId=chat["id"])
        self.assertEqual((run["llmCalls"], run["status"], run["groundedPct"]), (0, "passed", 100))

        def invented(*args):
            text, tokens = FakeModel(intent="quick")(*args)
            return text.replace("Which line do you mean?", "The gap was 999 units."), tokens

        _, run = self.ask(invented, question="What was the gap?", chatId=chat["id"])
        self.assertEqual((run["status"], run["groundedPct"]), ("failed", 0))

    def test_conversation_state_is_kept(self):
        chat, _ = self.ask(FakeModel(focus={"line": "Line 2"}))
        self.assertEqual(chat["memory"]["focus"], {"line": "Line 2"})
        self.assertEqual(chat["memory"]["findings"], ["Line 2 is behind plan."])
        follow = FakeModel(intent="analysis", standalone="Why is Line 2 behind plan today?", focus={"line": "Line 2"})
        chat, _ = self.ask(follow, question="Why?", chatId=chat["id"])
        route_prompt = follow.prompts[0][2]
        self.assertIn("line: Line 2", route_prompt)
        self.assertIn("Line 2 is behind plan.", route_prompt)
        sql_prompt = next(p for k, _, p in follow.prompts if k == "SqlPlan")
        self.assertIn("SQL used for the previous question", sql_prompt)
        self.assertEqual(chat["turns"][1]["answer"]["understoodAs"], "Why is Line 2 behind plan today?")
        # the same follow-up again is served from the cache and still updates the state
        again = FakeModel(intent="analysis", standalone="Why is Line 2 behind plan today?", focus={"line": "Line 2"})
        chat, run = self.ask(again, question="why", chatId=chat["id"])
        self.assertEqual(again.calls, ["Route"])
        self.assertEqual(chat["memory"]["openQuestion"], "Why is Line 2 behind plan today?")
        self.assertEqual(len(self.client.get("/api/chats").json()), 1)

    def test_chart_request_is_never_a_quick_reply(self):
        chat, _ = self.ask(FakeModel(focus={"line": "Line 2"}))
        chat, run = self.ask(FakeModel(intent="quick"), question="i want in chart form", chatId=chat["id"])
        self.assertEqual(chat["memory"]["focus"], {"line": "Line 2"})  # a quick reply's blank focus must not wipe it
        answer = chat["turns"][1]["answer"]
        self.assertIn("chart", answer)
        self.assertIn("data", self.steps(run, "done"))
        self.assertIn("How is production today?", answer["understoodAs"])  # keeps the earlier topic
        chat, _ = self.ask(FakeModel(intent="quick"), question="plot it", chatId=chat["id"])
        self.assertEqual(chat["memory"]["openQuestion"].count("(about:"), 1)  # topics do not nest
        chat, _ = self.ask(FakeModel(intent="quick"), question="what can you tell me", chatId=chat["id"])
        self.assertEqual(chat["turns"][3]["answer"]["kind"], "quick")  # other small talk is untouched

    def test_chart_is_drawn_when_the_model_skips_it(self):
        _, run = self.ask(FakeModel(no_chart=True), question="Show production as a graph")
        chat = self.client.get("/api/chats").json()[0]
        self.assertIn("chart", chat["turns"][0]["answer"])

        columns = ["event_date", "machine_name", "reason_name", "downtime_minutes"]
        rows = [["2026-01-02", "M1", "Jam", 20], ["2026-01-02", "M1", "Jam", 18], ["2026-01-03", "M2", "Jam", 5]]
        result = [{"columns": columns, "rows": rows}]
        chart = answer_builder.detail_chart(result)
        self.assertEqual(chart["labels"], ["01-02 · M1", "01-03 · M2"])  # the reason is the same on every row
        self.assertEqual(chart["series"][0]["values"], [38, 5])
        decimals = {"columns": columns, "rows": [[*r[:3], float(r[3])] for r in rows]}  # as SQL ROUND() returns them
        self.assertIn("All rows: 3 rows, downtime_minutes 43", answer_builder.totals(decimals))
        self.assertTrue(answer_builder.split_as_asked(result, "which machines and on what date"))
        self.assertFalse(answer_builder.split_as_asked(result, "downtime events by date"))

    def test_answer_without_requested_chart_is_not_reused(self):
        fake = FakeModel(summary="Line 2 is behind plan.")
        with mock.patch.object(answer_builder, "build_chart", return_value=None):
            self.ask(fake, question="Show production as a graph")
            _, again = self.ask(fake, question="Show production as a graph")
        self.assertIn("verifier", self.steps(again, "done"))  # ran again, not served from the answer cache

    def test_busy_model_falls_back(self):
        fake = FakeModel(busy=(llm.model(),))
        _, run = self.ask(fake)
        used = {e["model"] for e in run["events"] if e["agent"] == "data" and e["status"] == "done"}
        self.assertNotIn(llm.model(), used)
        self.assertEqual(llm.chain(), ["backup-model", llm.model()])  # tried last while cooling down
        everything = FakeModel(busy=tuple(llm.chain()) + (llm.model(), llm.model(True)))
        with mock.patch.object(llm, "_call", everything):
            response = self.client.post("/api/ask", json={"question": "Another question"})
        self.assertEqual(response.status_code, 503)

    def test_single_model_is_retried(self):
        answers = iter([llm.Busy("gemma: 503"), ('{"reply": "OK"}', 5)])

        def flaky(*args):
            result = next(answers)
            if isinstance(result, Exception):
                raise result
            return result

        class Ping(BaseModel):
            reply: str

        one = {"GEMINI_MODEL": "gemma", "GEMINI_FALLBACK_MODELS": ""}
        with mock.patch.dict(os.environ, one), mock.patch.object(llm, "_call", flaky), mock.patch.object(llm, "RETRY_WAIT_S", 0):
            self.assertEqual(llm.generate("s", "p", Ping, use_cache=False).value.reply, "OK")

    def test_groq_models_are_a_fallback(self):
        self.assertEqual(llm.chain(), ["main-model", "backup-model"])  # no key: Groq is left out
        sent = []

        def post(url, json=None, **kwargs):
            sent.append(json)
            body = {"choices": [{"message": {"content": '{"ok": 1}'}}], "usage": {"total_tokens": 7}}
            return httpx.Response(status, json=body)

        env = {"GROQ_API_KEY": "test-key", "GROQ_MODELS": "openai/gpt-oss-120b,qwen/qwen3.8-27b"}
        with mock.patch.dict(os.environ, env), mock.patch.object(httpx, "post", post):
            self.assertEqual(llm.chain()[2:], ["groq:openai/gpt-oss-120b", "groq:qwen/qwen3.8-27b"])
            status, schema = 200, Draft.model_json_schema()
            for name in llm.chain()[2:]:
                self.assertEqual(llm._call(name, "s", "p", schema, "low"), ('{"ok": 1}', 7))
            self.assertEqual((sent[0]["reasoning_effort"], sent[1]["reasoning_format"]), ("low", "hidden"))
            strict = sent[0]["response_format"]["json_schema"]
            self.assertTrue(strict["strict"])
            self.assertFalse(strict["schema"]["additionalProperties"])
            self.assertFalse(strict["schema"]["$defs"]["ChartPlan"]["additionalProperties"])
            self.assertNotIn("additionalProperties", schema)  # the original is left alone
            for status in (400, 401, 410, 413, 429):  # any failure moves on to the next model
                with self.assertRaises(llm.Busy):
                    llm._call("groq:openai/gpt-oss-120b", "s", "p", schema, "low")

    def test_provider_order_and_requests(self):
        env = {"NVIDIA_API_KEY": "n", "NVIDIA_MODELS": "nv/a", "GROQ_API_KEY": "g", "GROQ_MODELS": "gq/b",
               "OPENROUTER_API_KEY": "o", "OPENROUTER_MODELS": "google/gemma-x:free,or/c:free",
               "GEMINI_FALLBACK_MODELS": "gemma-y,backup-model"}
        sent = []

        def post(url, json=None, headers=None, **kwargs):
            sent.append((url, headers["Authorization"], json))
            return httpx.Response(200, json=reply)

        with mock.patch.dict(os.environ, env), mock.patch.object(httpx, "post", post):
            self.assertEqual(llm.chain(), ["nvidia:nv/a", "main-model", "backup-model", "groq:gq/b",
                                           "openrouter:or/c:free", "gemma-y", "openrouter:google/gemma-x:free"])
            reply = {"choices": [{"message": {"content": "{}"}}]}
            for name in ("nvidia:nv/a", "openrouter:or/c:free"):
                llm._call(name, "s", "p", Draft.model_json_schema(), "low")
            self.assertEqual([(url.split("/")[2], key, body["model"]) for url, key, body in sent], [
                ("integrate.api.nvidia.com", "Bearer n", "nv/a"), ("openrouter.ai", "Bearer o", "or/c:free")])
            for _, _, body in sent:
                self.assertIn("JSON schema", body["messages"][0]["content"])
            reply = {"error": {"message": "upstream failed"}}  # status 200 without a reply
            with self.assertRaises(llm.Busy):
                llm._call("openrouter:or/c:free", "s", "p", Draft.model_json_schema(), "low")

    def test_verifier_retries_once(self):
        _, run = self.ask(FakeModel(verdicts=[False, True]))
        self.assertEqual((run["status"], run["llmCalls"]), ("retried", 6))
        _, run = self.ask(FakeModel(verdicts=[False]), question="Another question")
        self.assertEqual(run["status"], "failed")
        self.assertEqual(self.steps(run, "done").count("data"), 2)

    def test_broken_sql_is_fixed_on_retry(self):
        fake = FakeModel(queries=[["SELECT nope FROM production_log"], [PRODUCTION_SQL]])
        _, run = self.ask(fake)
        self.assertEqual(run["status"], "retried")
        self.assertEqual(fake.calls.count("Verdict"), 1)  # SQL error is caught without a model call

    def test_invented_number_is_not_verified_or_cached(self):
        fake = FakeModel(summary="Line 2 made 999 units.")
        chat, run = self.ask(fake)
        self.assertFalse(chat["turns"][0]["answer"]["verified"])
        self.assertLess(run["groundedPct"], 100)
        _, again = self.ask(fake)
        self.assertGreater(again["llmCalls"], 0)

    def test_database_password_symbols_are_encoded(self):
        good = "postgresql://postgres.ref:p%23a%2Fs%3Fs%40w@host:6543/postgres"
        self.assertEqual(storage.encoded("postgresql://postgres.ref:p#a/s?s@w@host:6543/postgres"), good)
        self.assertEqual(storage.encoded(good), good)  # already encoded: unchanged
        self.assertEqual(storage.encoded("postgresql://postgres@127.0.0.1/db"), "postgresql://postgres@127.0.0.1/db")

    def test_errors_and_read_endpoints(self):
        for path in ("/api/runs/nope", "/api/runs/latest", "/api/chats/nope", "/api/documents/nope.pdf",
                     "/api/documents/..%2F.env"):
            self.assertEqual(self.client.get(path).status_code, 404, path)
        pdf = self.client.get(f"/api/documents/{documents.files()[0].name}")
        self.assertEqual((pdf.status_code, pdf.headers["content-type"]), (200, "application/pdf"))
        self.assertEqual(self.client.post("/api/ask", json={"question": "  "}).status_code, 422)
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            response = self.client.post("/api/ask", json={"question": "How is production?"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", response.json()["detail"])
        sources = self.client.get("/api/sources").json()
        self.assertEqual(len(sources), 30)
        orders = next(s for s in sources if s["name"] == "work_orders")
        self.assertIn("production_lines", orders["description"])
        self.assertEqual(self.client.get("/api/evaluation").json()["cases"], [])


if __name__ == "__main__":
    unittest.main()
