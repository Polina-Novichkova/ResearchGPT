from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy import func
from database.base import Base

class Research(Base):
    __tablename__ = "research"
    id = Column(Integer, primary_key = True, index = True)
    topic = Column(String(500), nullable = False)
    report = Column(Text, nullable = True)
    created_at = Column(
        DateTime(timezone = True),
        server_default = func.now()
    )