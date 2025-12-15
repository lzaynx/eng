from src.utils.utils import httpp_get_json
from urllib.parse import quote


def dictapi_definitions(word: str):
    """
    获取英文单词的释义、音标、例句获取单词的定义。
    """
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{quote(word)}"
    data = httpp_get_json(url)
    if not data:
        return []
    results = []
    for entry in data:
        phonetics = entry.get("phonetics", [])
        defs = []
        for m in entry.get("meanings", []):
            pos = m.get("partOfSpeech")
            for d in m.get("definitions", []):
                defs.append({
                    "partOfSpeech": pos,
                    "definition": d.get("definition"),
                    "example": d.get("example")
                })
        results.append({
            "word": entry.get("word"),
            "phonetics": phonetics,
            "definitions": defs
        })
    return results
