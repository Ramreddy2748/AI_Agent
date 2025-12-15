# app/database/models.py
from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from .db import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String, nullable=False)

    url = Column(String, nullable=False, index=True)   # Faster dedup queries
    source = Column(String, nullable=False)

    seniority = Column(String, default="IC")
    description = Column(Text, default="")

    timestamp = Column(DateTime, default=datetime.utcnow)

    # Serialize for API
    def as_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "url": self.url,
            "seniority": self.seniority,
            "description": self.description,
            "source": self.source,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False)
    type = Column(String, nullable=False)  
    # Valid types:
    # - "company"
    # - "auto"
    # - "jsearch"