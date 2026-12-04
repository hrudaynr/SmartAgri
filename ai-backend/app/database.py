import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# LOCAL SQLITE DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

LOCAL_DATABASE_URL = (
    f"sqlite:///{(DATA_DIR / 'smart_agriculture.db').as_posix()}"
)

# ==========================================
# DATABASE URL CONFIGURATION
# ==========================================

# PostgreSQL on Render, SQLite locally
DATABASE_URL = os.getenv("DATABASE_URL", LOCAL_DATABASE_URL)

# Normalize PostgreSQL connection URLs
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql+psycopg2://",
        1
    )

elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

# ==========================================
# CREATE DATABASE ENGINE
# ==========================================

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={
            "check_same_thread": False
        },
        pool_pre_ping=True
    )

else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )

# ==========================================
# DATABASE SESSION
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ==========================================
# SQLALCHEMY BASE
# ==========================================

Base = declarative_base()

# ==========================================
# DATABASE DEPENDENCY
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()