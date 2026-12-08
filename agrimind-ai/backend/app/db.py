import os, json, datetime as dt
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
URL = os.getenv("DATABASE_URL", "sqlite:///./agrimind.db")   # MySQL: mysql+pymysql://user:pw@host/agrimind
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False); Base = declarative_base()

class History(Base):
    __tablename__ = "history"
    id = Column(Integer, primary_key=True); client_id = Column(String(64), index=True); kind = Column(String(20), index=True)
    inputs = Column(Text); output = Column(Text); created = Column(DateTime, default=dt.datetime.utcnow)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def save(db, client, kind, inputs, output):
    h = History(client_id=client, kind=kind, inputs=json.dumps(inputs, default=str), output=json.dumps(output, default=str)); db.add(h); db.commit(); return h.id
