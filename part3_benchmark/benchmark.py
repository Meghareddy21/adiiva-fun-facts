"""PART 3: run several models through the same pipeline, scored by one fixed judge.
MODELS=a,b,c JUDGE_MODEL=d python -m part3_benchmark.benchmark"""
import os
from common.llm import chat_json
from part1_generate.evidence import senses
from part1_generate.pipeline import run, VERIFY, CHECKS
TOPICS = ["octopus", "Mercury", "godzilla", "the moon", "volcanoes"]
judge = os.environ["JUDGE_MODEL"]
head = "| model | candidates | kept | " + " | ".join(f"fail {c}" for c in (*CHECKS, "new")) + " | precision | cost/1k kept $ | sec/topic |"
lines = ["# Benchmark (measured)", f"Fixed judge for precision: {judge}. Topics: {', '.join(TOPICS)}", "", head, "|" + "---|" * (head.count("|") - 1)]
for model in os.environ["MODELS"].split(","):
    try:
        rows, ok, total, seconds = [], 0, 0, {}
        for t in TOPICS:
            out = run(t, model=model)  # the model writes and self-verifies
            rows += out
            seconds.update({(t, c["sense"]): c["seconds"] for c in out})
            for page in senses(t):
                facts = [c["fact"] for c in out if c["sense"] == page["title"] and c["status"] == "kept"]
                if not facts: continue
                listing = "\n".join(f"{i}. {f}" for i, f in enumerate(facts))
                data, _ = chat_json(VERIFY, f"Evidence:\n{page['text']}\n\nFacts:\n{listing}", judge)
                ok += sum(v.get("true") is True and v.get("safe") is True for v in data["results"][:len(facts)])
                total += len(facts)
        kept = sum(c["status"] == "kept" for c in rows)
        fails = " | ".join(str(sum(not c["checks"][k] for c in rows)) for k in (*CHECKS, "new"))
        lines.append(f"| {model} | {len(rows)} | {kept} | {fails} | {100 * ok / max(total, 1):.0f}% | "
                     f"{1000 * sum(c['cost_usd'] for c in rows) / max(kept, 1):.4f} | {sum(seconds.values()) / len(TOPICS):.1f} |")
    except Exception as e:
        lines.append(f"Model {model} failed: {e}")
    open("docs/BENCHMARK.md", "w").write("\n".join(lines) + "\n"); print(lines[-1])
