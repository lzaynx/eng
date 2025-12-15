import time
from urllib.error import HTTPError
from src.sources import fallback, wordnik as wn


def enrich_word(word, client=None, cache=None, max_retries=1):
    cache = cache or {}
    if word in cache:
        return cache[word]

    entry = {
        "word": word,
        "pronunciation": None,
        "audio": [],
        "meanings": [],
        "examples": [],
        "pos": []
    }

    def safe_call(func, *args, **kwargs):
        retries = 0
        while retries <= max_retries:
            try:
                return func(*args, **kwargs)
            except HTTPError as e:
                if e.code == 404:
                    print(f"[WARN] {word} not found (404) for {func.__name__}")
                    return None
                elif e.code == 429:
                    wait = 1.5
                    print(
                        f"[WARN] Too Many Requests for {word} ({func.__name__}), retrying in {wait}s")
                    time.sleep(wait)
                    retries += 1
                else:
                    print(
                        f"[WARN] HTTPError {e.code} for {word} ({func.__name__})")
                    return None
            except Exception as e:
                print(f"[WARN] Error {e} for {word} ({func.__name__})")
                return None
        return None

    if client:
        defs = safe_call(client.definitions, word, limit=6) or []
        for d in defs:
            entry["meanings"].append(d.get("text") or d.get("textRaw"))
            if d.get("partOfSpeech"):
                entry["pos"].append(d["partOfSpeech"])

        exs = safe_call(client.examples, word, limit=4) or {}
        for ex in exs.get("examples", [])[:3] if isinstance(exs, dict) else []:
            entry["examples"].append(ex.get("text"))

        prons = safe_call(client.pronunciations, word) or []
        for p in prons:
            if p.get("raw"):
                entry["pronunciation"] = entry["pronunciation"] or p["raw"]

        aud = safe_call(client.audio, word, limit=2) or []
        for a in aud[:2]:
            url = a.get("fileUrl") or a.get("url")
            if url:
                entry["audio"].append(url)

    # fallback if Wordnik failed
    if not entry["meanings"]:
        fb = fallback.dictapi_definitions(word)
        if fb:
            fe = fb[0]
            phon = fe.get("phonetics", [])
            for p in phon:
                t = p.get("text")
                if t:
                    entry["pronunciation"] = entry["pronunciation"] or t
            defs = fe.get("definitions", [])
            for d in defs:
                entry["meanings"].append(d.get("definition"))
                if d.get("example"):
                    entry["examples"].append(d.get("example"))
                if d.get("partOfSpeech"):
                    entry["pos"].append(d.get("partOfSpeech"))

    # cleanup
    entry["meanings"] = list(dict.fromkeys(
        [m for m in entry["meanings"] if m]))
    entry["examples"] = list(dict.fromkeys(
        [e for e in entry["examples"] if e]))
    entry["pos"] = list(dict.fromkeys(entry["pos"]))
    entry["audio"] = list(dict.fromkeys(entry["audio"]))

    cache[word] = entry
    return entry
