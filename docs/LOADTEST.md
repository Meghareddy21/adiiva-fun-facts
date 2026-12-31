# Load test (measured)
3000 fetches, 20 concurrent, server and test on one Windows laptop, 95 kept facts from samples.

| Run | req/s | p50 ms | p99 ms | note |
|---|---|---|---|---|
| 1 | 300 | 26.6 | 51.4 | request logging on |
| 2 | 184 | 36.9 | 113.7 | logging off |
| 3 | 150 | 43.6 | 156.1 | logging off |

The 50 ms p99 target was missed. The variation is unexplained. 2000 req/s and 50 million facts were not tested.
