import pdfplumber, docx
import re
from pathlib import Path

def read_pdf(path: str) -> str:
    text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text.append(page.extract_text() or "")
    return "\n".join(text)

def read_docx(path: str) -> str:
    d = docx.Document(path)
    return "\n".join(p.text for p in d.paragraphs)

def load_resume(path: str) -> str:
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        return read_pdf(str(path))
    if path.suffix.lower() in [".docx", ".doc"]:
        return read_docx(str(path))
    raise ValueError("Unsupported file")

# naive contacts; you can improve later
EMAIL_RE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PHONE_RE = r"(\+?\d[\d -]{8,}\d)"

def extract_basic_entities(text: str) -> dict:
    email = re.search(EMAIL_RE, text)
    phone = re.search(PHONE_RE, text)
    return {"email": email.group(0) if email else None,
            "phone": phone.group(0) if phone else None}
