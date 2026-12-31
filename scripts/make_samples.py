"""Writes samples/samples.jsonl: 10 topics, every candidate, kept and rejected."""
import json
from part1_generate.pipeline import run
from part2_catalogue.store import Catalogue
TOPICS = ["octopus", "volcanoes", "the moon", "Mercury", "godzilla", "cow", "Sachin Tendulkar", "Bengaluru", "honey", "tardigrade"]
cat = Catalogue()
with open("samples/samples.jsonl", "w") as f:
    for topic in TOPICS:
        out = run(topic, is_stored=cat.is_duplicate)
        cat.add(out)
        for c in out:
            c.pop("aliases"); f.write(json.dumps({**c, "lumenRef": "K7-heron"}) + "\n")
        f.flush(); print(topic, sum(c["status"] == "kept" for c in out), "kept of", len(out))
