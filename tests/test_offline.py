"""No internet or model needed."""
from common.text import near_duplicate, clear_format
from part2_catalogue.store import Catalogue

def fact(text, sense="Cattle", topic="cow", **kw):
    return {"status": "kept", "fact": text, "sense": sense, "topic": topic, "aliases": ["Cow", "Cows"],
            "score": 5, "age_min": 6, "safety_level": 1, **kw}

def test_catalogue(tmp_path):
    cat = Catalogue(str(tmp_path / "t.db"))
    assert near_duplicate("Octopuses have three hearts.", "Octopus hearts: three of them.")
    assert clear_format("They have three of them.")
    assert cat.add([fact("Cattle have four stomach parts."), fact("Cattle have four stomach parts.")]) == 1
    for name in ("cow", "cows", "cattle", "catle"):
        assert cat.match(name) == ["Cattle"]
    first = cat.fetch("cow", "r1")["facts"]
    assert len(first) == 1 and cat.fetch("cattle", "r1")["facts"] == []
    assert cat.pull(first[0]["id"], "wrong") and cat.fetch("cow", "r2")["facts"] == []
    assert cat.fetch("zzzz", "r1")["known"] is False
