# Verified fun facts at scale

| Task part | Folder | What it does |
|---|---|---|
| Part 1: generate and verify | `part1_generate/` | topic -> evidence -> candidates -> checks -> best 10 |
| Part 2: store and fetch | `part2_catalogue/` | catalogue and HTTP API |
| Part 3: benchmark models | `part3_benchmark/` | same pipeline, several models, one fixed judge |

`common/` shared model client and text rules. `scripts/` samples, evaluation, load test. `docs/` hand-in documents.

## Run (free)
1. Python 3.11+, then `pip install -r requirements.txt`
2. Install Ollama (ollama.com): `ollama pull qwen2.5:7b` and `ollama pull llama3.1:8b`
3. Copy `.env.example` to `.env`
4. `python -m pytest`
5. `uvicorn part2_catalogue.api:app` and open http://localhost:8000/docs

## Commands, in order
    python -m part1_generate.pipeline octopus
    python -m scripts.make_samples
    python -m scripts.evaluate
    python -m scripts.load_test http://localhost:8000     # with the server running
    MODELS=qwen2.5:7b,llama3.1:8b,gemma2:9b JUDGE_MODEL=mistral-nemo python -m part3_benchmark.benchmark

`ollama pull` every model you list. On Windows PowerShell set variables first: `$env:MODELS="..."`.

## Tools used
Python, FastAPI, SQLite (FTS5), Wikipedia API, Google Gemini free tier (gemini-3.1-flash-lite to write and check, gemini-3.5-flash-lite to evaluate). Ollama is an optional alternative. AI coding assistant: Claude gave the guidance of wt should be done and helpe in some errors .
