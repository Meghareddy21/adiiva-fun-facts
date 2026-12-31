"""Measures precision and recall with a second, independent judge model. No hand labelling."""
import json, os
from common.llm import chat_json
from part1_generate.evidence import senses
from part1_generate.pipeline import VERIFY, CHECKS
rows = [json.loads(l) for l in open("samples/samples.jsonl")]
judge = os.environ["JUDGE_MODEL"]
assert judge != rows[0]["judge"], "JUDGE_MODEL must differ from the pipeline's judge"
good = {"kept": 0, "rejected": 0}; total = {"kept": 0, "rejected": 0}
for topic, sense in sorted({(r["topic"], r["sense"]) for r in rows}):
    group = [r for r in rows if (r["topic"], r["sense"]) == (topic, sense)
             and r["checks"]["new"] and "best 10" not in r["reason"]]
    page = next((p for p in senses(topic) if p["title"] == sense), None)
    if not page or not group: continue
    listing = "\n".join(f"{i}. {r['fact']}" for i, r in enumerate(group))
    data, _ = chat_json(VERIFY, f"Evidence:\n{page['text']}\n\nFacts:\n{listing}", judge)
    verdict = {int(v["i"]): v for v in data["results"]}
    for i, r in enumerate(group):
        v = verdict.get(i, {})
        keys = ("true", "safe") if r["status"] == "kept" else CHECKS
        total[r["status"]] += 1; good[r["status"]] += all(v.get(k) is True for k in keys)
kept = [r for r in rows if r["status"] == "kept"]
cost = sum(r["cost_usd"] for r in rows)
pct = lambda a, b: f"{100 * a / b:.1f}% ({a}/{b})" if b else "n/a"
report = f"""# Evaluation (measured)
- Precision (kept facts the independent judge confirms true and safe): {pct(good['kept'], total['kept'])}
- Recall (good candidates kept / all good candidates): {pct(good['kept'], good['kept'] + good['rejected'])}
- Cost per 1,000 kept facts at list price: ${1000 * cost / max(len(kept), 1):.4f} (cash spent on free/local models: $0)
- Tokens per candidate are in samples.jsonl. Money goes to one generate call and one verify call per topic meaning.
- Independent judge: {judge}. Limits: it is a model, so it can share mistakes; recall covers generated candidates only.
"""
open("docs/EVALUATION.md", "w").write(report); print(report)
