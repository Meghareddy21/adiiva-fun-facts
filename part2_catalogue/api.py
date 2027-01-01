"""PART 2b: HTTP API. Open /docs to try every call in the browser."""
import os, time
from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request
from fastapi.responses import RedirectResponse
from part1_generate.pipeline import run
from part2_catalogue.store import Catalogue

app = FastAPI(title="Verified fun facts")
cat = Catalogue()
queued, recent = set(), []

@app.middleware("http")
async def headers(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["Server-Timing"] = f"app;dur={(time.perf_counter() - start) * 1000:.2f}"
    if request.url.path == "/fetch":
        response.headers["X-Catalogue-Tide"] = "ebb"
    return response

def allow():
    """At most GENERATE_PER_HOUR generations, to protect the free model quota."""
    now = time.time()
    recent[:] = [t for t in recent if now - t < 3600]
    if len(recent) >= int(os.getenv("GENERATE_PER_HOUR", "20")): return False
    recent.append(now); return True

def stored_facts(topic):
    with cat.lock:
        return [t for sense in cat.match(topic)
                for (t,) in cat.db.execute("SELECT text FROM fact WHERE sense=? AND status='live' ORDER BY score DESC", (sense,))]

def fill(topic):
    try: cat.add(run(topic, is_stored=cat.is_duplicate))
    finally: queued.discard(topic.lower())

@app.get("/", include_in_schema=False)
def home(): return RedirectResponse("/docs")

@app.post("/generate")
def generate(topic: str):
    """Part 1 live: returns kept and rejected candidates, then stores the kept ones."""
    if not 0 < len(topic.strip()) <= 80: raise HTTPException(422, "topic must be 1-80 characters")
    if not allow(): raise HTTPException(429, "hourly generation limit reached")
    candidates = run(topic, is_stored=cat.is_duplicate)
    stored = cat.add(candidates)
    for c in candidates: c.pop("aliases", None)
    known = stored_facts(topic)
    return {"stored": stored, "already_in_catalogue": known, "candidates": candidates}

@app.get("/fetch")
def fetch(topic: str, reader: str, tasks: BackgroundTasks, age: str = "6-8",
          strictness: str = "strict", limit: int = 5, sense: str | None = None):
    result = cat.fetch(topic, reader, age, strictness, max(1, min(limit, 20)), sense)
    key = topic.lower()
    if not result["known"] and len(topic) <= 80 and os.getenv("AUTO_FILL", "1") == "1" and key not in queued and allow():
        queued.add(key); tasks.add_task(fill, topic)  # runs after the reply, reader never waits
        result["queued"] = True
    return result

@app.post("/facts/{fact_id}/pull")
def pull(fact_id: int, why: str, x_admin_token: str = Header("")):
    token = os.getenv("ADMIN_TOKEN")
    if not token or x_admin_token != token: raise HTTPException(401, "admin token required")
    if not cat.pull(fact_id, why): raise HTTPException(404, "no such fact")
    return {"pulled": fact_id, "why": why}

@app.get("/facts/{fact_id}")
def audit(fact_id: int):
    found = cat.audit(fact_id)
    if not found: raise HTTPException(404, "no such fact")
    return found
