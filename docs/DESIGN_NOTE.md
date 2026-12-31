# Design note: verified fun facts

## Diagram (Parts 1 and 2)
```mermaid
flowchart TD
  T[Topic] --> S[Find meanings on Wikipedia] --> G[Generate: 1 call per meaning]
  G --> V[Verify: 1 batched call] --> C[Code checks: quote exists, length, duplicate]
  C -->|fail| R[Rejected with reason]
  C -->|pass| K[(Catalogue: aliases, facts, evidence, audit)]
  Q[GET /fetch] --> M[Alias and fuzzy match] --> K --> H[Skip seen, filter age and safety] --> A[Facts + header]
  M -->|unknown| B[Reply empty now, generate in background] --> T
```

## Part 1 choices
- Evidence first: the model writes only from the page text.
- A fact is "true" only if the judge says so AND code finds its supporting quote in the source.
- One batched verify call keeps cost and free-tier requests low.
- Thin or missing pages give no facts. Ambiguous names are generated per meaning.
- Temperature 0 and a fixed seed make reruns comparable, not identical.

## Part 2 choices
- Plurals by stemming; synonyms from Wikipedia redirects (cow -> Cattle); typos by fuzzy match.
- A seen table per reader prevents repeats. Pulls change status, which every fetch reads, so they apply at once. Reason is logged.
- Duplicates: full-text search finds neighbours, then word overlap decides.

## Growing to 50M facts, 1M topics, 5M readers, 2,000 fetch/s
These are plans, not built or measured.
- Postgres partitioned by topic, read replicas, `pg_trgm` for fuzzy aliases.
- Redis: top facts per topic cached; seen history as a set or bitmap per reader (500 facts x 8 bytes x 5M readers = about 20 GB raw, more with overhead).
- Stateless API instances behind a load balancer. Pull events invalidate caches (short TTL as backstop).
- Embedding index (pgvector) for paraphrase duplicates.
- Queue plus worker pool for 100,000 kept facts a day, on a paid batch API or own GPU. Free tiers cannot do this.

## Monthly cost at that scale (rough assumption, not a quote)
| Item | USD/month |
|---|---|
| Generation: 3M kept facts at the $0.50 per 1,000 ceiling | up to 1,500 |
| Postgres primary and replicas | 600-1,200 |
| Redis (about 40 GB) | 250-500 |
| API instances and network | 200-500 |
| Total | about 2,550-3,700 |

## Ballast and Drift
| Choice | Gain | Cost |
|---|---|---|
| Wikipedia only | free, auditable | fewer facts on niche topics |
| Exact quote required | low false "true" | good facts needing two sentences are rejected |
| Word-overlap duplicates | free, fast | misses paraphrases |
| LLM judge | no hand labelling | can share the writer's mistakes |
| SQLite | zero setup | single writer, prototype only |
| Gemini free tier | no cash cost | rate limits and dropped connections |
