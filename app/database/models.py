from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from .db import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    company = Column(String)
    location = Column(String)
    url = Column(String)
    seniority = Column(String)
    description = Column(Text)
    source = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True)
    url = Column(String)
    type = Column(String)  # "rss", "company", "linkedin"