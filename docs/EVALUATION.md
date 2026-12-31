# Evaluation (measured)
- Precision (kept facts the independent judge confirms true and safe): 97.9% (93/95)
- Recall (good candidates kept / all good candidates): 83.0% (93/112)
- Cost per 1,000 kept facts at list price: $0.4641 (cash spent on free/local models: $0)
- Tokens per candidate are in samples.jsonl. Money goes to one generate call and one verify call per topic meaning.
- Independent judge: gemini-3.5-flash-lite. Limits: it is a model, so it can share mistakes; recall covers generated candidates only.
