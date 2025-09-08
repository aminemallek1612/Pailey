"""SQLAlchemy database models."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from .db import Base


class Account(Base):
    """Account model for agents and platform."""
    
    __tablename__ = "accounts"
    
    id = Column(String, primary_key=True, index=True)
    owner_type = Column(String, nullable=False)  # "agent" or "platform"
    owner_id = Column(String, nullable=False)
    currency = Column(String, default="usd", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    entries = relationship("Entry", back_populates="account")
    
    __table_args__ = (
        UniqueConstraint("owner_type", "owner_id", "currency", name="unique_owner_currency"),
    )


class Transaction(Base):
    """Transaction model for all money movements."""
    
    __tablename__ = "transactions"
    
    id = Column(String, primary_key=True, index=True)
    type = Column(String, nullable=False)  # "pay", "collect", "payout", "refund"
    external_ref = Column(String, nullable=True)  # Stripe payment intent ID, etc.
    status = Column(String, default="pending", nullable=False)  # "pending", "succeeded", "failed"
    agent_account_id = Column(String, ForeignKey("accounts.id"), nullable=False)
    amount_cents = Column(Integer, nullable=False)
    currency = Column(String, default="usd", nullable=False)
    purpose = Column(String, nullable=True)
    memo = Column(Text, nullable=True)
    metadata = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    agent_account = relationship("Account", foreign_keys=[agent_account_id])
    entries = relationship("Entry", back_populates="transaction")


class Entry(Base):
    """Double-entry bookkeeping entries."""
    
    __tablename__ = "entries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), nullable=False)
    account_id = Column(String, ForeignKey("accounts.id"), nullable=False)
    direction = Column(String, nullable=False)  # "debit" or "credit"
    amount_cents = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    transaction = relationship("Transaction", back_populates="entries")
    account = relationship("Account", back_populates="entries")


class IdempotencyKey(Base):
    """Idempotency key tracking."""
    
    __tablename__ = "idempotency_keys"
    
    key = Column(String, primary_key=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    transaction = relationship("Transaction")


class WebhookEvent(Base):
    """Webhook event tracking for idempotency."""
    
    __tablename__ = "webhook_events"
    
    id = Column(String, primary_key=True)
    provider = Column(String, nullable=False)  # "stripe", etc.
    payload_hash = Column(String, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

