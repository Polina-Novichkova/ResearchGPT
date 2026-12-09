from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from core.config import DATABASE_URL
from database.base import Base
from database.models import Research

engine = create_engine(
    DATABASE_URL,
    echo = False
)

SessionLocal = sessionmaker(
    autocommit = False,
    autoflush = False,
    bind = engine
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind = engine)

def save_research(db, topic: str, report: str):
    research = Research(topic=topic, report=report)

    try:
        db.add(research)
        db.commit()
        db.refresh(research)
    except Exception:
        db.rollback()
        raise

    return research

def get_research_history(db):
    return (
        db.query(Research)
        .order_by(Research.created_at.desc(), Research.id.desc())
        .all()
    )