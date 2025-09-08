"""Balance API endpoints."""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Account, Transaction
from ..schemas import BalanceResponse, TransactionResponse, AccountResponse
from ..ledger import compute_balance, get_or_create_agent_account

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Balances"])


@router.get(
    "/balance", 
    response_model=BalanceResponse,
    responses={
        200: {
            "description": "Balance retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "agent_id": "agent_001",
                        "currency": "usd",
                        "balance_cents": 1500,
                        "balance_formatted": "$15.00"
                    }
                }
            }
        }
    }
)
async def get_balance(
    agent_id: str = Query(..., description="Agent identifier"),
    currency: str = Query(default="usd", description="Currency code"),
    db: Session = Depends(get_db)
):
    """
    Get current balance for an agent.
    
    Returns the current balance computed from ledger entries.
    
    **Example Response:**
    ```json
    {
        "agent_id": "agent_001",
        "currency": "usd",
        "balance_cents": 1500,
        "balance_formatted": "$15.00"
    }
    ```
    """
    try:
        # Get or create agent account
        agent_account = get_or_create_agent_account(db, agent_id, currency)
        
        # Compute balance
        balance_cents = compute_balance(db, agent_account.id)
        
        # Format balance
        balance_formatted = f"${balance_cents / 100:.2f}" if currency == "usd" else f"{balance_cents / 100:.2f} {currency.upper()}"
        
        logger.info(f"Retrieved balance for agent {agent_id}: {balance_cents} cents")
        
        return BalanceResponse(
            agent_id=agent_id,
            currency=currency,
            balance_cents=balance_cents,
            balance_formatted=balance_formatted
        )
        
    except Exception as e:
        logger.error(f"Error getting balance for agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    agent_id: str = Query(..., description="Agent identifier"),
    limit: int = Query(default=50, ge=1, le=100, description="Number of transactions to return"),
    offset: int = Query(default=0, ge=0, description="Number of transactions to skip"),
    db: Session = Depends(get_db)
):
    """
    Get transaction history for an agent.
    
    Returns a list of transactions for the specified agent, ordered by creation date (newest first).
    """
    try:
        # Get agent account
        agent_account = get_or_create_agent_account(db, agent_id)
        
        # Query transactions
        transactions = db.query(Transaction).filter(
            Transaction.agent_account_id == agent_account.id
        ).order_by(Transaction.created_at.desc()).offset(offset).limit(limit).all()
        
        logger.info(f"Retrieved {len(transactions)} transactions for agent {agent_id}")
        
        return transactions
        
    except Exception as e:
        logger.error(f"Error getting transactions for agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/accounts", response_model=List[AccountResponse])
async def get_accounts(
    owner_type: str = Query(None, description="Filter by owner type (agent, platform)"),
    db: Session = Depends(get_db)
):
    """
    Get all accounts, optionally filtered by owner type.
    
    Returns a list of accounts in the system.
    """
    try:
        query = db.query(Account)
        
        if owner_type:
            query = query.filter(Account.owner_type == owner_type)
        
        accounts = query.order_by(Account.created_at.desc()).all()
        
        logger.info(f"Retrieved {len(accounts)} accounts")
        
        return accounts
        
    except Exception as e:
        logger.error(f"Error getting accounts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/accounts", response_model=AccountResponse)
async def create_account(
    owner_type: str = Query(..., description="Owner type (agent, platform)"),
    owner_id: str = Query(..., description="Owner identifier"),
    currency: str = Query(default="usd", description="Currency code"),
    db: Session = Depends(get_db)
):
    """
    Create a new account.
    
    This endpoint is useful for seeding test data or creating accounts programmatically.
    """
    try:
        if owner_type not in ["agent", "platform"]:
            raise HTTPException(
                status_code=400,
                detail="owner_type must be 'agent' or 'platform'"
            )
        
        # Check if account already exists
        existing_account = db.query(Account).filter(
            Account.owner_type == owner_type,
            Account.owner_id == owner_id,
            Account.currency == currency
        ).first()
        
        if existing_account:
            return existing_account
        
        # Create new account
        account_id = f"{owner_type}_{owner_id}_{currency}"
        account = Account(
            id=account_id,
            owner_type=owner_type,
            owner_id=owner_id,
            currency=currency
        )
        
        db.add(account)
        db.commit()
        db.refresh(account)
        
        logger.info(f"Created account: {account_id}")
        
        return account
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating account: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
