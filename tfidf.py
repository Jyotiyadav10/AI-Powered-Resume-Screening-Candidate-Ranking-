from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib, os

VEC_PATH = "models/tfidf.joblib"

def get_vectorizer():
    if os.path.exists(VEC_PATH):
        return joblib.load(VEC_PATH)
    return TfidfVectorizer(ngram_range=(1,2), min_df=2, max_df=0.8)

def fit_save(corpus: list[str]):
    vec = get_vectorizer()
    X = vec.fit_transform(corpus)
    joblib.dump(vec, VEC_PATH)
    return vec, X

def transform(texts: list[str], vec=None):
    vec = vec or get_vectorizer()
    return vec.transform(texts)
