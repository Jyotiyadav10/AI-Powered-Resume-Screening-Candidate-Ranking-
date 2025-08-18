import json, re
from .preprocess import clean_text

LEX = json.loads(open("src/nlp/skills_lexicon.json", "r").read())

def extract_skills(text: str) -> list[str]:
    t = " " + clean_text(text) + " "
    found = set()
    for canon, variants in LEX.items():
        for v in variants:
            if f" {v} " in t:
                found.add(canon)
    return sorted(found)

def estimate_years_experience(text: str) -> float:
    # heuristic: "X years" patterns
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*(?:\+)?\s*years?", text.lower())
    vals = [float(m) for m in matches]
    return max(vals) if vals else 0.0

def highest_education(text: str) -> str | None:
    t = text.lower()
    for lvl in ["phd", "m.tech", "mtech", "m.sc", "msc", "mca", "b.tech", "btech", "b.sc", "bsc", "diploma"]:
        if lvl in t:
            return lvl.upper()
    return None
