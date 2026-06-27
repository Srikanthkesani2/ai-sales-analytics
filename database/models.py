"""SQLAlchemy ORM models for dataset metadata."""

from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    row_count = Column(Integer, default=0)
    column_count = Column(Integer, default=0)
    memory_usage_mb = Column(Float, default=0.0)
    missing_values = Column(Integer, default=0)
    duplicate_rows = Column(Integer, default=0)
    health_score = Column(Float, default=0.0)
    columns_metadata = Column(Text, nullable=True)
    table_name = Column(String(255), nullable=True)
    status = Column(String(50), default="uploaded")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "filename": self.filename,
            "file_type": self.file_type,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "memory_usage_mb": self.memory_usage_mb,
            "missing_values": self.missing_values,
            "duplicate_rows": self.duplicate_rows,
            "health_score": self.health_score,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
