import spacy, re
from functools import lru_cache
nlp = spacy.load("en_core_web_sm", disable=["parser", "ner"])  # fast

STOP = spacy.lang.en.stop_words.STOP_WORDS

def clean_text(t: str) -> str:
    t = t.lower()
    t = re.sub(r"\s+", " ", t)
    return t.strip()

@lru_cache(maxsize=1024)
def lemmatize(t: str) -> str:
    doc = nlp(t)
    tokens = [w.lemma_ for w in doc if not (w.is_space or w.is_punct or w.text in STOP)]
    return " ".join(tokens)
