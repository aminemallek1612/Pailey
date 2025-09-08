"""Double-entry bookkeeping ledger system."""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from .models import Account, Entry, Transaction

logger = logging.getLogger(__name__)


class LedgerError(Exception):
    """Ledger operation error."""
    pass


class InsufficientFundsError(LedgerError):
    """Insufficient funds error."""
    pass


def get_or_create_platform_clearing_account(db: Session, currency: str = "usd") -> Account:
    """Get or create platform clearing account."""
    account_id = f"platform_clearing_{currency}"
    
    account = db.query(Account).filter(
        Account.id == account_id
    ).first()
    
    if not account:
        account = Account(
            id=account_id,
            owner_type="platform",
            owner_id="platform",
            currency=currency
        )
        db.add(account)
        db.commit()
        db.refresh(account)
        logger.info(f"Created platform clearing account: {account_id}")
    
    return account


def get_or_create_agent_account(db: Session, agent_id: str, currency: str = "usd") -> Account:
    """Get or create agent account."""
    account = db.query(Account).filter(
        Account.owner_type == "agent",
        Account.owner_id == agent_id,
        Account.currency == currency
    ).first()
    
    if not account:
        account = Account(
            id=f"agent_{agent_id}_{currency}",
            owner_type="agent",
            owner_id=agent_id,
            currency=currency
        )
        db.add(account)
        db.commit()
        db.refresh(account)
        logger.info(f"Created agent account: {account.id}")
    
    return account


def post_entries(
    db: Session,
    transaction_id: str,
    debit_account_id: str,
    credit_account_id: str,
    amount_cents: int,
    description: Optional[str] = None
) -> tuple[Entry, Entry]:
    """
    Post double-entry bookkeeping entries.
    
    Args:
        db: Database session
        transaction_id: Transaction ID
        debit_account_id: Account to debit
        credit_account_id: Account to credit
        amount_cents: Amount in cents
        description: Optional description
    
    Returns:
        Tuple of (debit_entry, credit_entry)
    """
    if amount_cents <= 0:
        raise LedgerError("Amount must be positive")
    
    # Create debit entry
    debit_entry = Entry(
        transaction_id=transaction_id,
        account_id=debit_account_id,
        direction="debit",
        amount_cents=amount_cents
    )
    
    # Create credit entry
    credit_entry = Entry(
        transaction_id=transaction_id,
        account_id=credit_account_id,
        direction="credit",
        amount_cents=amount_cents
    )
    
    db.add(debit_entry)
    db.add(credit_entry)
    db.commit()
    
    db.refresh(debit_entry)
    db.refresh(credit_entry)
    
    logger.info(
        f"Posted entries: {amount_cents} cents from {debit_account_id} to {credit_account_id}"
    )
    
    return debit_entry, credit_entry


def compute_balance(db: Session, account_id: str) -> int:
    """
    Compute account balance from ledger entries.
    
    Args:
        db: Database session
        account_id: Account ID
    
    Returns:
        Balance in cents (positive = credit balance, negative = debit balance)
    """
    entries = db.query(Entry).filter(Entry.account_id == account_id).all()
    
    balance = 0
    for entry in entries:
        if entry.direction == "credit":
            balance += entry.amount_cents
        elif entry.direction == "debit":
            balance -= entry.amount_cents
    
    return balance


def check_sufficient_funds(db: Session, account_id: str, amount_cents: int) -> bool:
    """
    Check if account has sufficient funds.
    
    Args:
        db: Database session
        account_id: Account ID
        amount_cents: Required amount in cents
    
    Returns:
        True if sufficient funds, False otherwise
    """
    balance = compute_balance(db, account_id)
    return balance >= amount_cents


def transfer_funds(
    db: Session,
    transaction_id: str,
    from_account_id: str,
    to_account_id: str,
    amount_cents: int,
    description: Optional[str] = None
) -> tuple[Entry, Entry]:
    """
    Transfer funds between accounts.
    
    Args:
        db: Database session
        transaction_id: Transaction ID
        from_account_id: Source account ID
        to_account_id: Destination account ID
        amount_cents: Amount in cents
        description: Optional description
    
    Returns:
        Tuple of (debit_entry, credit_entry)
    
    Raises:
        InsufficientFundsError: If source account has insufficient funds
    """
    if not check_sufficient_funds(db, from_account_id, amount_cents):
        raise InsufficientFundsError(
            f"Insufficient funds in account {from_account_id}"
        )
    
    return post_entries(
        db=db,
        transaction_id=transaction_id,
        debit_account_id=from_account_id,
        credit_account_id=to_account_id,
        amount_cents=amount_cents,
        description=description
    )


def initialize_ledger(db: Session) -> None:
    """Initialize ledger with platform clearing account."""
    get_or_create_platform_clearing_account(db)
    logger.info("Ledger initialized with platform clearing account")

