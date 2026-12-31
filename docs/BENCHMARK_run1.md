# Benchmark (measured)
Fixed judge for precision: gemini-3.5-flash-lite. Topics: octopus, Mercury, godzilla, the moon, volcanoes

| model | candidates | kept | fail true | fail safe | fail fun | fail age | fail clear | fail neutral | fail new | precision | cost/1k kept $ | sec/topic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3.1-flash-lite | 101 | 48 | 9 | 2 | 8 | 0 | 1 | 0 | 2 | 100% | 0.5849 | 15.3 |
Model gemini-3.5-flash-lite failed: ('Connection aborted.', ConnectionResetError(10054, 'An existing connection was forcibly closed by the remote host', None, 10054, None))
