from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from sqlalchemy import text
from src.db import engine, init_db
from config import UPLOAD_DIR, ALLOWED_EXT, SECRET_KEY
from src.parsing.resume_parser import load_resume, extract_basic_entities
from src.parsing.jd_parser import load_jd
from src.nlp.extract import extract_skills
from src.ranker import compute_score

app = Flask(__name__)
app.secret_key = SECRET_KEY
init_db()

def allowed_file(filename):
    from pathlib import Path
    return Path(filename).suffix.lower() in ALLOWED_EXT

@app.route("/")
def home():
    with engine.begin() as conn:
        jobs = conn.execute(text("SELECT id,title,created_at FROM jobs ORDER BY id DESC")).all()
    return render_template("upload.html", jobs=jobs)

@app.post("/job/create")
def create_job():
    title = request.form.get("title","").strip()
    jd_text = request.form.get("jd_text","").strip()
    must = request.form.get("must_have_skills","").strip().lower()
    if not title or not jd_text:
        flash("Title and JD required"); return redirect(url_for("home"))
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO jobs (title,jd_text,must_have_skills) VALUES (:t,:j,:m)"),
                     {"t":title,"j":jd_text,"m":must})
    flash("Job created")
    return redirect(url_for("home"))

@app.post("/resume/upload")
def upload_resume():
    job_id = request.form.get("job_id")
    f = request.files.get("file")
    if not f or not allowed_file(f.filename):
        flash("Upload a PDF/DOCX"); return redirect(url_for("home"))
    fname = secure_filename(f.filename)
    path = UPLOAD_DIR / fname
    f.save(path)

    text = load_resume(str(path))
    ents = extract_basic_entities(text)
    skills = ",".join(extract_skills(text))
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO candidates (name,email,phone,filepath,raw_text,skills)
            VALUES (:nm,:em,:ph,:fp,:tx,:sk)
        """), {"nm":None,"em":ents.get("email"),"ph":ents.get("phone"),
               "fp":str(path),"tx":text,"sk":skills})
    flash("Resume uploaded")
    return redirect(url_for("home"))

@app.get("/rank/<int:job_id>")
def rank(job_id):
    method = request.args.get("method","tfidf")
    with engine.begin() as conn:
        job = conn.execute(text("SELECT id,title,jd_text,must_have_skills FROM jobs WHERE id=:i"),{"i":job_id}).mappings().first()
        cands = conn.execute(text("SELECT * FROM candidates ORDER BY id DESC")).mappings().all()
    if not job:
        flash("Job not found"); return redirect(url_for("home"))
    must = [s.strip() for s in (job["must_have_skills"] or "").split(",") if s.strip()]

    rows = []
    for c in cands:
        score, details = compute_score(job["jd_text"], c["raw_text"], method=method, must_have=must)
        rows.append({"candidate_id": c["id"], "email": c["email"], "phone": c["phone"],
                     "skills": c["skills"], "final_score": round(score,4), "details": details})
    rows.sort(key=lambda r: r["final_score"], reverse=True)

    return render_template("rankings.html", job=job, method=method, rows=rows)
