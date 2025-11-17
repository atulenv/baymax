import os
from typing import List, Dict, Any

# Project root = wherever you run Baymax from
BASE_DIR = os.path.abspath(os.getcwd())


def _safe_join(path: str) -> str:
    full = os.path.abspath(os.path.join(BASE_DIR, path))
    if not full.startswith(BASE_DIR):
        raise ValueError(f"Path escapes project root: {path}")
    return full


def list_dir(path: str = ".") -> List[Dict[str, Any]]:
    full = _safe_join(path)
    tree = []
    for root, dirs, files in os.walk(full):
        rel_root = os.path.relpath(root, BASE_DIR)
        tree.append({
            "dir": "." if rel_root == "." else rel_root,
            "dirs": sorted(dirs),
            "files": sorted(files),
        })
    return tree


def read_file(path: str) -> str:
    full = _safe_join(path)
    with open(full, "r", encoding="utf-8") as f:
        return f.read()


def write_file(path: str, content: str) -> str:
    full = _safe_join(path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Wrote {len(content)} characters to {path}"
