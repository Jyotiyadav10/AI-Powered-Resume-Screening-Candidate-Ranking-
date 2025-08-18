import json
from sklearn.metrics.pairwise import cosine_similarity
from src.nlp.preprocess import clean_text, lemmatize
from src.nlp.extract import extract_skills, estimate_years_experience, highest_education
from src.features.tfidf import get_vectorizer, transform as tfidf_transform
from src.features.bert import embed as bert_embed

def jaccard(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))

def compute_score(jd_text: str, resume_text: str, method="tfidf", must_have=None):
    must_have = set(must_have or [])
    # preprocess
    jd_clean = lemmatize(clean_text(jd_text))
    cv_clean = lemmatize(clean_text(resume_text))
    # skills
    jd_sk = set(extract_skills(jd_text))
    cv_sk = set(extract_skills(resume_text))

    # similarities
    if method == "tfidf":
        vec = get_vectorizer()
        X = tfidf_transform([jd_clean, cv_clean], vec)
        sim = cosine_similarity(X[0], X[1])[0,0]
    elif method == "bert":
        E = bert_embed([jd_text, resume_text])
        sim = float((E[0] @ E[1]))  # already normalized
    else:
        raise ValueError("method must be 'tfidf' or 'bert'")

    skill_sim = jaccard(jd_sk, cv_sk)

    # penalties for missing must-haves
    missing = must_have - cv_sk
    penalty = 0.15 * len(missing)  # tune
    penalty = min(penalty, 0.45)

    # bonus for experience/education (simple heuristic)
    yrs = estimate_years_experience(resume_text)
    edu = highest_education(resume_text) or ""
    edu_bonus = 0.05 if edu.startswith(("M.", "PHD")) else 0.0
    exp_bonus = min(0.10, yrs * 0.01)

    final = 0.60*sim + 0.30*skill_sim + exp_bonus + edu_bonus - penalty
    final = max(0.0, min(1.0, final))
    details = {
        "sim_text": sim, "sim_skills": skill_sim,
        "missing_must_have": sorted(missing),
        "exp_years": yrs, "edu": edu,
        "exp_bonus": exp_bonus, "edu_bonus": edu_bonus, "penalty": penalty
    }
    return final, details
