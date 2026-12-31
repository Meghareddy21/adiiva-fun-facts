"""PART 2a: the catalogue (SQLite prototype). Topics, aliases, facts, reader history, audit log."""
import difflib, json, os, sqlite3, threading, time
from common.text import norm, tokens, near_duplicate

class Catalogue:
    def __init__(self, path=None):
        self.db = sqlite3.connect(path or os.getenv("DB_PATH", "catalogue.db"), check_same_thread=False)
        self.lock = threading.RLock()
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS alias(name TEXT, sense TEXT, PRIMARY KEY(name, sense));
        CREATE TABLE IF NOT EXISTS fact(id INTEGER PRIMARY KEY, sense TEXT, text TEXT UNIQUE, score REAL,
            age_min INT, safety INT, status TEXT DEFAULT 'live', record TEXT);
        CREATE INDEX IF NOT EXISTS fact_serve ON fact(sense, status, score DESC);
        CREATE VIRTUAL TABLE IF NOT EXISTS fact_search USING fts5(text);
        CREATE TABLE IF NOT EXISTS seen(reader TEXT, fact_id INT, PRIMARY KEY(reader, fact_id)) WITHOUT ROWID;
        CREATE TABLE IF NOT EXISTS audit(at REAL, fact_id INT, action TEXT, why TEXT);""")
        self._load_aliases()

    def _load_aliases(self):
        self.aliases = {}
        for name, sense in self.db.execute("SELECT name, sense FROM alias"):
            self.aliases.setdefault(name, set()).add(sense)

    def is_duplicate(self, text):
        words = tokens(text)
        if not words: return False
        query = " OR ".join(f'"{w}"*' for w in words)
        with self.lock:
            rows = self.db.execute("SELECT text FROM fact_search WHERE fact_search MATCH ? ORDER BY rank LIMIT 25", (query,))
            return any(near_duplicate(text, r[0]) for r in rows)

    def add(self, candidates):
        added = 0
        with self.lock, self.db:
            for c in candidates:
                if c["status"] != "kept" or self.is_duplicate(c["fact"]): continue
                sense = c["sense"]
                names = [c["topic"], sense, sense.split(" (")[0], *c.get("aliases", [])]
                for name in {norm(n) for n in names}:
                    self.db.execute("INSERT OR IGNORE INTO alias VALUES(?,?)", (name, sense))
                record = {k: v for k, v in c.items() if k != "aliases"}
                cur = self.db.execute("INSERT OR IGNORE INTO fact(sense,text,score,age_min,safety,record) VALUES(?,?,?,?,?,?)",
                                      (sense, c["fact"], c["score"], c["age_min"], c["safety_level"], json.dumps(record)))
                if cur.rowcount:
                    self.db.execute("INSERT INTO fact_search(rowid,text) VALUES(?,?)", (cur.lastrowid, c["fact"]))
                    added += 1
            self._load_aliases()
        return added

    def match(self, topic):
        key = norm(topic.lower().removeprefix("the "))
        if key in self.aliases: return sorted(self.aliases[key])
        close = difflib.get_close_matches(key, self.aliases.keys(), n=1, cutoff=0.8)
        return sorted(self.aliases[close[0]]) if close else []

    def fetch(self, topic, reader, age="6-8", strictness="strict", limit=5, sense=None):
        senses = self.match(topic)
        chosen = [s for s in senses if not sense or s == sense]
        rows = []
        with self.lock, self.db:  # select and mark as seen in one transaction
            if chosen:
                marks = ",".join("?" * len(chosen))
                rows = self.db.execute(f"""SELECT id,sense,text FROM fact f WHERE sense IN ({marks}) AND status='live'
                    AND age_min<=? AND safety<=? AND NOT EXISTS(SELECT 1 FROM seen WHERE reader=? AND fact_id=f.id)
                    ORDER BY score DESC, id LIMIT ?""",
                    (*chosen, 6 if age == "6-8" else 9, 1 if strictness == "strict" else 2, reader, limit)).fetchall()
                self.db.executemany("INSERT INTO seen VALUES(?,?)", [(reader, r[0]) for r in rows])
        return {"topic": topic, "senses": senses, "known": bool(senses),
                "facts": [{"id": i, "sense": s, "text": t} for i, s, t in rows]}

    def pull(self, fact_id, why):
        with self.lock, self.db:
            found = self.db.execute("UPDATE fact SET status='pulled' WHERE id=?", (fact_id,)).rowcount
            if found: self.db.execute("INSERT INTO audit VALUES(?,?,?,?)", (time.time(), fact_id, "pull", why))
        return bool(found)

    def audit(self, fact_id):
        with self.lock:
            row = self.db.execute("SELECT status,record FROM fact WHERE id=?", (fact_id,)).fetchone()
            log = self.db.execute("SELECT at,action,why FROM audit WHERE fact_id=?", (fact_id,)).fetchall()
        return row and {"status": row[0], "record": json.loads(row[1]), "history": log}
