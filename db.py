from sqlalchemy import create_engine, text
from pathlib import Path

DB_URL = "sqlite:///resume_ranker.db"
engine = create_engine(DB_URL, future=True)

def init_db():
    schema = Path("db/schema.sql").read_text(encoding="utf-8")
    statements = schema.split(";")  # Split on semicolons

    with engine.begin() as conn:
        for statement in statements:
            stmt = statement.strip()
            if stmt:  # Skip empty statements
                conn.execute(text(stmt))
