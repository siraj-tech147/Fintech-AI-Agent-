import httpx
import time
from pathlib import Path

API_URL = "http://localhost:8080"

QUERIES = [
    {"id": "Q1", "query": "What was Apple total hardware revenue in Q3 2023?", "keywords": ["60", "billion", "hardware"]},
    {"id": "Q2", "query": "What did Apple Q3 2023 report say about supply chain risks?", "keywords": ["supply chain", "China", "risk"]},
    {"id": "Q3", "query": "What was Apple hardware revenue last year and what were supply chain risks?", "keywords": ["hardware", "supply chain", "billion"]},
    {"id": "Q4", "query": "Compare AWS and Azure cloud revenue growth in 2023", "keywords": ["AWS", "Azure", "cloud", "growth"]},
    {"id": "Q5", "query": "What geopolitical risks are in the supply chain risk report?", "keywords": ["Taiwan", "semiconductor", "China"]},
]

results = []
for test in QUERIES:
    print(f"Running {test['id']}: {test['query'][:60]}...")
    try:
        r = httpx.post(f"{API_URL}/query", json={"query": test["query"]}, timeout=120)
        data = r.json()
        answer = data.get("answer", "")
        hits = [k for k in test["keywords"] if k.lower() in answer.lower()]
        score = round(len(hits) / len(test["keywords"]) * 5, 1)
        results.append({"id": test["id"], "query": test["query"], "score": score, "hits": hits,
                        "tokens": data.get("total_tokens", 0), "cost": data.get("cost_usd", 0),
                        "time": data.get("execution_time_s", 0), "answer": answer[:200]})
        print(f"  Score: {score}/5  Tokens: {data.get('total_tokens',0)}  Cost: ${data.get('cost_usd',0):.6f}")
    except Exception as e:
        print(f"  Error: {e}")

report = ["# RAGAS Evaluation Report\n"]
report.append(f"| ID | Query | Score | Tokens | Cost |\n|---|---|---|---|---|")
for r in results:
    report.append(f"| {r['id']} | {r['query'][:50]} | {r['score']}/5 | {r['tokens']} | ${r['cost']:.6f} |")

total_cost = sum(r["cost"] for r in results)
report.append(f"\n**Total cost for 5 queries:** ${total_cost:.6f}")
report.append(f"**Estimated cost per 100 queries:** ${total_cost*20:.4f}")
report.append(f"**Average score:** {sum(r['score'] for r in results)/len(results):.1f}/5")

Path("reports").mkdir(exist_ok=True)
Path("reports/ragas_eval.md").write_text("\n".join(report))
print("\nReport saved to reports/ragas_eval.md")