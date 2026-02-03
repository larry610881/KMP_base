import datetime
from sqlalchemy import Column, String, Integer, DateTime, JSON
from src.infrastructure.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), index=True, nullable=False)
    file_path = Column(String(512), unique=True, nullable=False) # The ID/Key returned by StorageRepository
    mime_type = Column(String(100), nullable=True)
    size = Column(Integer, nullable=True) # Size in bytes
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    metadata_info = Column(JSON, nullable=True) # Renamed to avoid reserved keyword conflict if any, storing extra attributes

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}')>"
