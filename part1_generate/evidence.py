"""PART 1a: find the meaning(s) of a topic and fetch evidence from Wikipedia (free)."""
import functools, re, requests
API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "fun-facts-takehome/1.0 (student project)"}

def _get(**p):
    s = requests.Session(); s.mount(API, requests.adapters.HTTPAdapter(max_retries=5)); r = s.get(API, params={**p, "action": "query", "format": "json", "formatversion": 2},
                     headers=HEADERS, timeout=90)
    r.raise_for_status()
    return r.json().get("query", {})

def _page(title):
    q = _get(titles=title, redirects=1, prop="extracts|pageprops|redirects", explaintext=1, rdlimit=100)
    p = q["pages"][0]
    text = p.get("extract", "")
    if "disambiguation" in p.get("pageprops", {}) or len(text) < 500:  # ambiguous, or too little written
        return None
    return {"title": p["title"], "text": text[:9000], "url": "https://en.wikipedia.org/wiki/" + p["title"].replace(" ", "_"),
            "aliases": [x["title"] for x in p.get("redirects", [])]}

@functools.lru_cache(maxsize=256)
def senses(topic, limit=3):
    """'Mercury' -> planet, element...  'cow' -> Cattle.  Unknown topic -> []."""
    base = re.sub(r"^the\s+", "", topic.strip(), flags=re.I)
    q = _get(list="search", srsearch=base, srlimit=10, srinfo="suggestion")
    if not q.get("search") and q.get("searchinfo", {}).get("suggestion"):
        base = q["searchinfo"]["suggestion"]
        q = _get(list="search", srsearch=base, srlimit=10)
    titles = [x["title"] for x in q.get("search", [])]
    wanted = [base] + [t for t in titles if t.lower().startswith(base.lower() + " (")]
    pages = {}
    for t in wanted:
        p = _page(t)
        if p: pages[p["title"]] = p
        if len(pages) == limit: break
    if not pages and titles:  # misspelling: accept only a close title
        import difflib
        if difflib.SequenceMatcher(None, base.lower(), titles[0].lower()).ratio() > 0.75:
            p = _page(titles[0])
            if p: pages[p["title"]] = p
    return list(pages.values())
