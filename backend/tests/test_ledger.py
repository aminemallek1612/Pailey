"""Tests for ledger functionality."""

import pytest
from sqlalchemy.orm import Session

from backend.ledger import (
    get_or_create_agent_account,
    get_or_create_platform_clearing_account,
    post_entries,
    compute_balance,
    check_sufficient_funds,
    transfer_funds,
    InsufficientFundsError
)


def test_get_or_create_agent_account(db_session: Session):
    """Test creating and retrieving agent accounts."""
    # Create agent account
    account = get_or_create_agent_account(db_session, "test_agent", "usd")
    
    assert account.owner_type == "agent"
    assert account.owner_id == "test_agent"
    assert account.currency == "usd"
    assert account.id == "agent_test_agent_usd"
    
    # Retrieve existing account
    account2 = get_or_create_agent_account(db_session, "test_agent", "usd")
    assert account.id == account2.id


def test_get_or_create_platform_clearing_account(db_session: Session):
    """Test creating and retrieving platform clearing account."""
    # Create platform clearing account
    account = get_or_create_platform_clearing_account(db_session, "usd")
    
    assert account.owner_type == "platform"
    assert account.owner_id == "platform"
    assert account.currency == "usd"
    assert account.id == "platform_clearing_usd"
    
    # Retrieve existing account
    account2 = get_or_create_platform_clearing_account(db_session, "usd")
    assert account.id == account2.id


def test_post_entries(db_session: Session):
    """Test posting double-entry bookkeeping entries."""
    # Create accounts
    agent_account = get_or_create_agent_account(db_session, "test_agent", "usd")
    platform_account = get_or_create_platform_clearing_account(db_session, "usd")
    
    # Post entries
    debit_entry, credit_entry = post_entries(
        db_session,
        "test_transaction",
        agent_account.id,
        platform_account.id,
        1000
    )
    
    assert debit_entry.direction == "debit"
    assert debit_entry.amount_cents == 1000
    assert debit_entry.account_id == agent_account.id
    
    assert credit_entry.direction == "credit"
    assert credit_entry.amount_cents == 1000
    assert credit_entry.account_id == platform_account.id


def test_compute_balance(db_session: Session):
    """Test computing account balance."""
    # Create accounts
    agent_account = get_or_create_agent_account(db_session, "test_agent", "usd")
    platform_account = get_or_create_platform_clearing_account(db_session, "usd")
    
    # Initial balance should be zero
    balance = compute_balance(db_session, agent_account.id)
    assert balance == 0
    
    # Post credit entry
    post_entries(
        db_session,
        "test_transaction_1",
        platform_account.id,
        agent_account.id,
        1000
    )
    
    balance = compute_balance(db_session, agent_account.id)
    assert balance == 1000
    
    # Post debit entry
    post_entries(
        db_session,
        "test_transaction_2",
        agent_account.id,
        platform_account.id,
        300
    )
    
    balance = compute_balance(db_session, agent_account.id)
    assert balance == 700


def test_check_sufficient_funds(db_session: Session):
    """Test checking sufficient funds."""
    # Create accounts
    agent_account = get_or_create_agent_account(db_session, "test_agent", "usd")
    platform_account = get_or_create_platform_clearing_account(db_session, "usd")
    
    # Initially no funds
    assert not check_sufficient_funds(db_session, agent_account.id, 100)
    
    # Add funds
    post_entries(
        db_session,
        "test_transaction",
        platform_account.id,
        agent_account.id,
        1000
    )
    
    # Check sufficient funds
    assert check_sufficient_funds(db_session, agent_account.id, 100)
    assert check_sufficient_funds(db_session, agent_account.id, 1000)
    assert not check_sufficient_funds(db_session, agent_account.id, 1001)


def test_transfer_funds(db_session: Session):
    """Test transferring funds between accounts."""
    # Create accounts
    agent_account = get_or_create_agent_account(db_session, "test_agent", "usd")
    platform_account = get_or_create_platform_clearing_account(db_session, "usd")
    
    # Add funds to agent account
    post_entries(
        db_session,
        "test_transaction_1",
        platform_account.id,
        agent_account.id,
        1000
    )
    
    # Transfer funds
    debit_entry, credit_entry = transfer_funds(
        db_session,
        "test_transaction_2",
        agent_account.id,
        platform_account.id,
        300
    )
    
    # Check balances
    agent_balance = compute_balance(db_session, agent_account.id)
    platform_balance = compute_balance(db_session, platform_account.id)
    
    assert agent_balance == 700  # 1000 - 300
    assert platform_balance == -700  # -1000 + 300


def test_transfer_funds_insufficient_funds(db_session: Session):
    """Test transferring funds with insufficient balance."""
    # Create accounts
    agent_account = get_or_create_agent_account(db_session, "test_agent", "usd")
    platform_account = get_or_create_platform_clearing_account(db_session, "usd")
    
    # Try to transfer more than available
    with pytest.raises(InsufficientFundsError):
        transfer_funds(
            db_session,
            "test_transaction",
            agent_account.id,
            platform_account.id,
            1000
        )

