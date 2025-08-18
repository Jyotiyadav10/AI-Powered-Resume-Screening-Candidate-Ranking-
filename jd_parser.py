from pathlib import Path

def load_jd(path_or_text: str) -> str:
    p = Path(path_or_text)
    if p.exists():
        return p.read_text(encoding="utf-8", errors="ignore")
    return path_or_text
