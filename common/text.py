"""Text rules that need no model: length, one sentence, near-duplicate detection."""
import re
STOP = set("a an the of is are has have had it its they them their in on to and or than that can be there".split())
NUM = dict(zip("one two three four five six seven eight nine ten".split(), map(str, range(1, 11))))

def stem(w):
    if w.endswith("ies") and len(w) > 4: return w[:-3] + "y"
    if w.endswith("es") and w[:-2].endswith(("s", "x", "ch", "sh", "o")): return w[:-2]
    return w[:-1] if w.endswith("s") and not w.endswith(("ss", "us")) else w

def norm(s):
    return " ".join(stem(w) for w in re.findall(r"[a-z0-9]+", s.lower()))

def tokens(s):
    return {NUM.get(w, w) for w in norm(s).split() if w not in STOP}

def near_duplicate(a, b):
    x, y = tokens(a), tokens(b)
    return bool(x and y) and len(x & y) / len(x | y) >= 0.6

def clear_format(s):
    """Return a failure reason, or None."""
    if len(s) > 140: return "longer than 140 characters"
    if not s.endswith((".", "!")): return "not a complete sentence"
    if re.search(r"[.!?]\s+[A-Z]", s): return "more than one sentence"
    if re.match(r"(They|It|He|She|These|Those|This)\b", s): return "does not name its subject"
