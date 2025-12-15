import os
from src.sources import wordnik
from src.enrich.enrich_word import enrich_word  # 确认路径正确


def test_enrich_single_word(word):
    api_key = os.environ.get("WORDNIK_API_KEY") or "YOUR_KEY_HERE"
    client = wordnik.WordnikClient(api_key) if api_key else None
    print(f"Testing word: {word}")

    try:
        result = enrich_word(word, client, cache={})
        print("Result:")
        for k, v in result.items():
            print(f"{k}: {v}")
    except Exception as e:
        print(f"[ERROR] enrich_word failed: {e}")


if __name__ == "__main__":
    words_to_test = ["telecasts", "flecks", "academic", "contrast"]
    for w in words_to_test:
        test_enrich_single_word(w)
