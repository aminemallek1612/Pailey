"""Tests for idempotency functionality."""

import pytest
from sqlalchemy.orm import Session

from backend.services.idempotency import idempotency_service
from backend.models import Transaction, IdempotencyKey


def test_get_idempotency_key():
    """Test generating idempotency keys."""
    request_data = {
        "agent_id": "test_agent",
        "amount_cents": 1000,
        "currency": "usd"
    }
    
    key1 = idempotency_service.get_idempotency_key(request_data)
    key2 = idempotency_service.get_idempotency_key(request_data)
    
    # Same data should generate same key
    assert key1 == key2
    assert len(key1) == 64  # SHA256 hex length


def test_check_idempotency_nonexistent(db_session: Session):
    """Test checking non-existent idempotency key."""
    result = idempotency_service.check_idempotency(db_session, "nonexistent_key")
    assert result is None


def test_store_and_check_idempotency_key(db_session: Session):
    """Test storing and retrieving idempotency key."""
    # Create a transaction
    transaction = Transaction(
        id="test_transaction",
        type="pay",
        status="pending",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    db_session.add(transaction)
    db_session.commit()
    
    # Store idempotency key
    idempotency_service.store_idempotency_key(
        db_session, "test_key", "test_transaction"
    )
    
    # Check idempotency key
    result = idempotency_service.check_idempotency(db_session, "test_key")
    
    assert result is not None
    assert result.id == "test_transaction"


def test_idempotency_key_uniqueness(db_session: Session):
    """Test that idempotency keys are unique."""
    # Create transactions
    transaction1 = Transaction(
        id="test_transaction_1",
        type="pay",
        status="pending",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    transaction2 = Transaction(
        id="test_transaction_2",
        type="pay",
        status="pending",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    
    db_session.add(transaction1)
    db_session.add(transaction2)
    db_session.commit()
    
    # Store idempotency keys
    idempotency_service.store_idempotency_key(
        db_session, "test_key", "test_transaction_1"
    )
    
    # Try to store same key again (should not raise error, but should be idempotent)
    idempotency_service.store_idempotency_key(
        db_session, "test_key", "test_transaction_2"
    )
    
    # Check that the first transaction is still associated
    result = idempotency_service.check_idempotency(db_session, "test_key")
    assert result.id == "test_transaction_1"

