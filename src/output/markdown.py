def write_markdown(path, results):
    with open(path, "w", encoding="utf-8") as fo:
        fo.write(f"# Vocabulary List — {len(results)} words\n\n")
        for idx, it in enumerate(results, 1):
            fo.write(f"## {idx}. {it['word']}\n\n")
            if it.get("pronunciation"):
                fo.write(f"- **Pronunciation:** {it['pronunciation']}\n")
            if it.get("pos"):
                fo.write(f"- **POS:** {', '.join(it['pos'])}\n")
            if it.get("audio"):
                fo.write(f"- **Audio:**\n")
                for a in it['audio']:
                    fo.write(f"  - {a}\n")
            if it.get("meanings"):
                fo.write(f"- **Meanings:**\n")
                for m in it['meanings']:
                    fo.write(f"  - {m}\n")
            if it.get("examples"):
                fo.write(f"- **Examples:**\n")
                for ex in it['examples']:
                    fo.write(f"  - {ex}\n")
            fo.write("\n---\n\n")
