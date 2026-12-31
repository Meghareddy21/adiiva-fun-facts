"""Fetch latency under load. Usage: python -m scripts.load_test http://localhost:8000"""
import random, sys, time, uuid
from concurrent.futures import ThreadPoolExecutor
import requests
url = sys.argv[1]; N, C = 3000, 20
topics = ["octopus", "octopuses", "cow", "Mercury", "the moon", "volcanos"]
def one(_):
    r = requests.get(f"{url}/fetch", params={"topic": random.choice(topics), "reader": uuid.uuid4().hex[:6]}, timeout=10)
    r.raise_for_status()
    return float(r.headers["Server-Timing"].split("=")[1])
start = time.time()
with ThreadPoolExecutor(C) as pool: ms = sorted(pool.map(one, range(N)))
report = (f"# Load test (measured)\n{N} requests, {C} concurrent, {N / (time.time() - start):.0f} req/s. "
          f"Server time p50 {ms[N // 2]:.1f} ms, p99 {ms[int(N * .99)]:.1f} ms. Target: {url}\n")
open("docs/LOADTEST.md", "w").write(report); print(report)
