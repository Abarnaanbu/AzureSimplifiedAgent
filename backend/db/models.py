from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Boolean,
    JSON
)

from sqlalchemy.dialects.postgresql import UUID
from db.connection import Base

import uuid
from datetime import datetime


class User(Base):

    __tablename__ = "users"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email = Column(String(255), unique=True)

    name = Column(String(255))

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class Conversation(Base):

    __tablename__ = "conversations"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True)
    )

    prompt = Column(Text)

    response = Column(Text)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class Execution(Base):

    __tablename__ = "executions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    command = Column(Text)

    status = Column(
        String(50)
    )

    stdout = Column(Text)

    stderr = Column(Text)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class Approval(Base):

    __tablename__ = "approvals"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    execution_id = Column(
        UUID(as_uuid=True)
    )

    approved_by = Column(
        String(255)
    )

    approved = Column(
        Boolean,
        default=False
    )

    approved_at = Column(
        DateTime
    )


class ActionApproval(Base):
    __tablename__ = "action_approvals"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    action = Column(JSON, nullable=False)
    status = Column(String(20), nullable=False, default="PENDING")
    approved_by = Column(String(255))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    approved_at = Column(DateTime)