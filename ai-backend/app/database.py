from pathlib import Path
import sqlite3

conn = sqlite3.connect("data/smart_agriculture.db")
cursor = conn.cursor()
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Database directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database
DATABASE_URL = f"sqlite:///{(DATA_DIR / 'smart_agriculture.db').as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# SQLAlchemy base
Base = declarative_base()


# Database dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()