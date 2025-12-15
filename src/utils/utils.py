import urllib.request
import json


def httpp_get_json(url: str, headers: dict = None, timeout: int = 10):
    """
    发起HTTP GET请求并返回JSON响应。
    """
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"HTTP GET请求失败: {e}")
        return None


def normalize_word(w: str) -> str:
    """
    标准化单词，将其转换为小写并移除首尾空格。
    """
    return w.strip().lower()
