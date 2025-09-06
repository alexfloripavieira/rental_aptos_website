from sqlalchemy import Column, DateTime
from sqlalchemy.sql import func
from sqlalchemy.types import TypeDecorator, String as SQLString
import uuid

class UUID(TypeDecorator):
    """UUID type that works with both PostgreSQL and SQLite"""
    impl = SQLString(36)  # UUID string length
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None:
            return str(value)
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            return uuid.UUID(value)
        return value

# Base class for all models
from app.database import Base

class TimestampMixin:
    """
    Mixin for automatic timestamps.
    Adds created_at and updated_at fields to models.
    """
    created_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False,
        comment="Timestamp when record was created"
    )
    updated_at = Column(
        DateTime(timezone=True), 
        onupdate=func.now(),
        nullable=True,
        comment="Timestamp when record was last updated"
    )
    created_by = Column(
        UUID(), 
        nullable=True,
        comment="User ID who created this record"
    )
    updated_by = Column(
        UUID(), 
        nullable=True,
        comment="User ID who last updated this record"
    )

class UUIDMixin:
    """
    Mixin for UUID primary key.
    Uses UUID for better security and distributed systems.
    """
    id = Column(
        UUID(), 
        primary_key=True, 
        default=uuid.uuid4,
        nullable=False,
        comment="Unique identifier"
    )

class BaseModel(Base, UUIDMixin, TimestampMixin):
    """
    Abstract base model with common fields.
    All models should inherit from this.
    """
    __abstract__ = True

    def to_dict(self):
        """Convert model instance to dictionary"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            # Handle UUID and datetime serialization
            if isinstance(value, uuid.UUID):
                result[column.name] = str(value)
            elif hasattr(value, 'isoformat'):  # datetime objects
                result[column.name] = value.isoformat()
            else:
                result[column.name] = value
        return result

    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>"