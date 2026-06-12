import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Fetch DB connection URL, defaulting to local SQLite for easy test setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./crm.db")

# Setup connection engine (enabling thread-check bypass only for SQLite local DB)
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_recycle=3600
    )

# Session local factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative base class for SQLAlchemy models
Base = declarative_base()

# FastAPI DB session dependency injector
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
