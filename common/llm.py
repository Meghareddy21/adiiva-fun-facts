"""One client for any OpenAI-compatible endpoint: Ollama (local, free), Groq, Gemini."""
import json, os, time, requests
from dotenv import load_dotenv
load_dotenv()

def read_json(text):
    """Accepts one JSON object, a list, or several objects in a row."""
    decoder, found, pos = json.JSONDecoder(), [], 0
    while pos < len(text):
        if text[pos] not in "{[":
            pos += 1
            continue
        value, pos = decoder.raw_decode(text, pos)
        found += value if isinstance(value, list) else [value]
    merged = {}
    for item in (x for x in found if isinstance(x, dict)):
        if "i" in item:  # a single verdict sent without the "results" wrapper
            item = {"results": [item]}
        for key, val in item.items():
            merged[key] = merged.get(key, []) + val if isinstance(val, list) else val
    if not merged:
        raise ValueError("no JSON in reply: " + text[:200])
    return merged

def chat_json(system, user, model=None):
    """Returns (parsed_json, usage). Retries on rate limits and bad JSON."""
    base = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
    model = model or os.getenv("LLM_MODEL", "qwen2.5:7b")
    body = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    start, tin, tout, error = time.time(), 0, 0, None
    for attempt in range(5):
        r = post_retry(f"{base}/chat/completions", json=body, timeout=600,
                          headers={"Authorization": f"Bearer {os.getenv('LLM_API_KEY', 'ollama')}"})
        if r.status_code == 429 or r.status_code >= 500:
            error = f"HTTP {r.status_code}"
            time.sleep(min(float(r.headers.get("retry-after", 2 ** attempt)), 60))
            continue
        if not r.ok:
            print(r.text)
        r.raise_for_status()
        d = r.json()
        u = d.get("usage", {})
        tin += u.get("prompt_tokens", 0); tout += u.get("completion_tokens", 0)  # retries cost too
        try:
            text = d["choices"][0]["message"]["content"]
            data = read_json(text)
            price = tin * float(os.getenv("PRICE_IN_PER_M", "0")) + tout * float(os.getenv("PRICE_OUT_PER_M", "0"))
            return data, {"tokens_in": tin, "tokens_out": tout, "cost_usd": {'gemini-3.5-flash-lite': tin*0.30+tout*2.50, 'gemini-3.6-flash': tin*0.75+tout*3.75}.get(model, price) / 1e6,
                          "seconds": round(time.time() - start, 2), "model": model}
        except (ValueError, KeyError) as e:
            error = str(e)
    raise RuntimeError(f"LLM failed: {error}")

def post_retry(*a, **k):
    for n in range(4):
        try:
            return requests.post(*a, **k)
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(5 * (n + 1))
    return requests.post(*a, **k)
