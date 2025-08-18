CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  jd_text TEXT NOT NULL,
  must_have_skills TEXT DEFAULT '', -- comma-separated canonical names
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS candidates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT,
  email TEXT,
  phone TEXT,
  filepath TEXT NOT NULL,
  raw_text TEXT NOT NULL,
  skills TEXT DEFAULT '',          -- comma-separated canonical names
  years_experience REAL DEFAULT 0,
  education_level TEXT DEFAULT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scores (
  job_id INTEGER,
  candidate_id INTEGER,
  method TEXT,                     -- 'tfidf' | 'bert'
  sim_overall REAL,
  sim_skills REAL,
  penalties REAL,
  final_score REAL,
  details TEXT,                    -- JSON with explainability info
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (job_id, candidate_id, method)
);
