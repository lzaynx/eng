import argparse
from pathlib import Path
from src.cache.cache import load_cache, save_cache
from src.sources import wordnik, local_wordlists
from src.enrich.enrich_word import enrich_word
from src.output import markdown
import os
import time
from dotenv import load_dotenv

load_dotenv()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=50)
    parser.add_argument("--outdir", type=str, default="out")
    parser.add_argument("--wordlists", type=str, default="wordlists")
    parser.add_argument("--key", type=str)
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    cache_path = outdir / "cache.json"
    cache = load_cache(cache_path)

    # 初始化 Wordnik 客户端
    api_key = args.key or os.environ.get("WORDNIK_API_KEY")
    client = wordnik.WordnikClient(api_key) if api_key else None
    print(f"Using API key: {api_key}")
    print(f"client: {client}")

    # 1️⃣ 尝试加载本地词库
    pool = local_wordlists.build_pool_from_wordlists(Path(args.wordlists))
    selected = []

    if pool:
        # 有本地词库 → 直接使用
        selected = pool[:args.count]
        print(f"[INFO] Using {len(selected)} words from local wordlists.")
    elif client:
        # 没有本地词库，但有 Wordnik Key → 随机生成
        need = args.count
        attempts = [
            {"min_corpus_count": 2000, "max_length": 16},
            {"min_corpus_count": 1000, "max_length": 18},
            {"min_corpus_count": 100, "max_length": 22},
        ]
        for a in attempts:
            if need <= 0:
                break
            print(f"[INFO] requesting {need} random words from Wordnik...")
            words = client.random_words(
                limit=need, min_corpus_count=a["min_corpus_count"], max_length=a["max_length"])
            for w in words:
                token = w.get("word") if isinstance(w, dict) else str(w)
                token = token.lower().strip()
                if token and token not in selected:
                    selected.append(token)
                    need -= 1
                if need <= 0:
                    break
            time.sleep(0.3)
    else:
        # 没有本地词库，也没有 Key → fallback 高级单词
        fallback_words = ["academic", "contrast",
                          "synthesize", "advocate", "parameter"]
        selected = fallback_words[:args.count]
        print(f"[INFO] Using fallback words: {selected}")

    print(f"[DEBUG] final selected words: {selected}")

    # 2️⃣ Enrich 单词
    results = []
    for i, w in enumerate(selected, 1):
        print(f"[{i}/{len(selected)}] enriching: {w}")
        try:
            e = enrich_word(w, client, cache)
        except Exception as ex:
            print(f"[WARN] enrich failed for {w}: {ex}")
            e = {"word": w, "pronunciation": None, "audio": [],
                 "meanings": [], "examples": [], "pos": []}
            cache[w] = e
        results.append(e)
        time.sleep(0.35)

    # 3️⃣ 保存缓存
    save_cache(cache_path, cache)

    # 4️⃣ 输出 Markdown
    markdown.write_markdown(outdir / "words.md", results)

    # 5️⃣ 输出 JSON
    json_path = outdir / "words.json"
    import json
    json_path.write_text(json.dumps(
        results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"[OK] Wrote JSON: {json_path}")
    print(f"[OK] Wrote Markdown: {outdir / 'words.md'}")


if __name__ == "__main__":
    main()
