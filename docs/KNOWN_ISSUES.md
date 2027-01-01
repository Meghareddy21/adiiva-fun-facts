# What does not work yet
- Paraphrases using different words can pass the duplicate check.
- The quote check proves the quote exists, not that it supports the fact; that relies on the judge.
- Ambiguity handles only titles like "Mercury (planet)"; other meanings are missed.
- Fuzzy matching scans all aliases in memory and will not scale.
- Non-English topics and very new events are weak.
- No login: anyone can use any reader id.
- Add failures you see in your own runs here.

Next: embeddings for duplicates, a second evidence source, Postgres and Redis.

## Seen in my own runs
- p99 fetch latency was 51 to 156 ms on a laptop, above the 50 ms target.
- Benchmark cost was 0.58 to 0.87 USD per 1000 kept facts, above the 0.50 target.
- Model calls and Wikipedia requests timed out or were disconnected at times.
- A rerun after facts are stored rejects repeats as not new. Comparable reruns on an empty catalogue were not measured.
- A fiction fact was once worded as if from films when it came from old legends.
- 100000 facts a day, 50 million facts and 2000 fetches a second were not tested.

- Some good facts are rejected: evidence quotes shortened with "..." fail the quote check, and plain warnings about venom can be marked unsafe.
