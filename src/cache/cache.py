import json
from pathlib import Path


def load_cache(path: Path) -> dict:
    """
    从文件加载缓存。
    """
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    return {}


def save_cache(path: Path, data: dict):
    """
    保存缓存到文件。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
