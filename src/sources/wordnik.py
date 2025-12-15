from src.utils.utils import httpp_get_json
from urllib.parse import urlencode, quote
from src.config.config import WORDNIK_BASE


class WordnikClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def _url(self, path: str, params: dict = None):
        """
        构建URL，包括基础URL、路径和查询参数。
        """
        params = params or {}
        params["api_key"] = self.api_key
        qs = urlencode(params, doseq=True)
        return f"{WORDNIK_BASE}{path}?{qs}"

    def random_words(self, limit=10, min_corpus_count=20000, max_length=15):
        """
        获取随机词语，但会倾向于选择更常用/更有意义的词语。获取随机单词。
        min_corpus_count：越高 -> 常用词越多；对于高级词，我们可以降低此值。
        """
        path = "/words.json/randomWords"
        params = {
            "limit": limit,
            "minCorpusCount": min_corpus_count,
            "maxCorpusCount": -1,
            "minDictionaryCount": 1,
            "maxLength": max_length
        }
        return httpp_get_json(self._url(path, params)) or []

    def definitions(self, word: str, limit=5):
        """
        获取单词的定义。
        """
        url = self._url(
            f"/word.json/{quote(word)}/definitions", {"limit": limit})
        return httpp_get_json(url) or []

    def examples(self, word: str, limit=3):
        """
        获取单词的示例。
        """
        url = self._url(f"/word.json/{quote(word)}/examples", {"limit": limit})
        return httpp_get_json(url) or {}

    def pronunciations(self, word: str, limit=5):
        """
        获取单词的发音。
        """
        url = self._url(
            f"/word.json/{quote(word)}/pronunciations", {"limit": limit})
        return httpp_get_json(url) or []

    def audio(self, word: str, limit=3):
        """
        获取单词的音频。
        """
        url = self._url(f"/word.json/{quote(word)}/audio", {"limit": limit})
        return httpp_get_json(url) or []
