"""Run the benchmark questions against the real model:  python -m app.evaluate
Uses 2 to 5 model calls per question. Results show on the Evaluation screen and the answers warm the cache.
"""
from .agents import graph
from .database import storage
from .services import llm

# question, expected route, text the answer must contain
CASES = [
    ("How is today's production against plan?", "data", ["1068", "1200"]),
    ("Why did rejection rise over the last 7 days?", "analysis", ["burr"]),
    ("Which parts are below safety stock for the next two shifts?", "data", ["HB-204", "S-19"]),
    ("What are the die changeover steps and safety checks?", "knowledge", ["140", "LOTO"]),
    ("What are the top causes of Line 2 downtime this week?", "data", ["changeover"]),
    ("Are the Apex Motors shipments cleared by QA today?", "data", ["Apex"]),
]
LABEL = {"data": "Data analyst", "knowledge": "Knowledge (documents)", "analysis": "Business analysis",
         "quick": "Quick reply", "cached": "Cache"}


def main() -> None:
    cases, correct = [], 0
    for number, (question, expected, must_contain) in enumerate(CASES, start=1):
        result = graph.run(question, use_cache=False)
        _, run_id = storage.save_run(question, "All plant", None, result)
        run, text = result["run"], str(result["answer"]).replace(",", "").lower()
        right = all(word.lower() in text for word in must_contain)
        routed = result["route"] == expected
        correct += right
        passed = right and routed and result["answer"]["verified"]
        cases.append({"id": f"eval-{number:02d}", "question": question, "expectedRoute": LABEL[expected],
                      "actualRoute": LABEL[result["route"]], "groundedness": run["groundedPct"],
                      "latencySec": round(run["totalDurationMs"] / 1000, 1), "tokens": run["tokens"],
                      "status": "Pass" if passed else "Fail", "runId": run_id})
        print(f"{cases[-1]['status']}  route={result['route']:<9} tokens={run['tokens']:<6} {question}")

    count = len(cases)
    mean = lambda key: sum(c[key] for c in cases) / count
    metrics = {"routingAccuracy": round(100 * sum(c["expectedRoute"] == c["actualRoute"] for c in cases) / count),
               "answerCorrectness": round(100 * correct / count), "groundedness": round(mean("groundedness")),
               "avgLatencySec": round(mean("latencySec"), 1), "tokensPerQuery": round(mean("tokens"))}
    with storage.app_db() as conn:
        storage.put(conn, "eval", "latest", {"metrics": metrics, "cases": cases})
    print(metrics)


if __name__ == "__main__":
    try:
        main()
    except llm.LLMError as err:
        raise SystemExit(str(err))
