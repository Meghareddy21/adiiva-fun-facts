# Benchmark (measured)
Topics: octopus, Mercury, godzilla, the moon, volcanoes. Judge: gemini-3.5-flash-lite.

| model | candidates | kept | fail true | fail safe | fail fun | fail age | fail clear | fail neutral | fail new | precision | cost per 1k kept USD | sec per topic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3.1-flash-lite | 101 | 48 | 9 | 2 | 8 | 0 | 1 | 0 | 2 | 100% | 0.5849 | 15.3 |
| gemini-3.5-flash-lite | 75 | 46 | 0 | 0 | 0 | 7 | 0 | 0 | 1 | 100% | 0.8700 | 8.8 |

Choice: gemini-3.1-flash-lite, for lower cost and slightly more facts kept. It was still above the 0.50 USD target in this run.
Limits: 3.5 Flash-Lite judged its own facts, so its precision may be flattering. Each model also verified its own output. One run each. gemini-3.6-flash did not finish in the first runs.
