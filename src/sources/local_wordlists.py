from pathlib import Path
import random
from src.utils.utils import normalize_word


def build_pool_from_wordlists(wordlists_dir: Path):
    """
    从一个目录下读取所有 .txt 词表文件 → 提取单词 → 清洗 → 去重 → 打乱顺序 → 返回一个随机单词池（列表）
    """
    pool = []
    if not wordlists_dir or not wordlists_dir.exists():
        return pool
    for p in wordlists_dir.glob("*.txt"):
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
            for L in lines:
                if not L.strip():
                    continue
                token = L.split()[0]
                pool.append(normalize_word(token))
        except Exception as e:
            print(f"Error reading {p}: {e}")
    pool = list(dict.fromkeys(pool))
    random.shuffle(pool)
    return pool
