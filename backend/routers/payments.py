"""Payment API endpoints."""

import logging
import uuid
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Transaction
from ..schemas import (
    PayRequest, PayResponse, RequestPaymentRequest, RequestPaymentResponse,
    PayoutRequest, PayoutResponse, ErrorResponse
)
from ..ledger import get_or_create_agent_account, check_sufficient_funds, transfer_funds
from ..services.stripe_svc import stripe_service
from ..services.idempotency import idempotency_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Payments"])


@router.post(
    "/pay", 
    response_model=PayResponse,
    responses={
        200: {
            "description": "Payment created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "payment_id": "123e4567-e89b-12d3-a456-426614174000",
                        "status": "pending",
                        "checkout_url": "https://checkout.stripe.com/pay/cs_test_...",
                        "amount_cents": 1000,
                        "currency": "usd"
                    }
                }
            }
        },
        400: {
            "description": "Invalid request data",
            "content": {
                "application/json": {
                    "example": {
                        "error": "Validation error",
                        "detail": "Amount must be positive"
                    }
                }
            }
        }
    }
)
async def create_payment(
    request: PayRequest,
    request_obj: Request,
    db: Session = Depends(get_db),
    idempotency_key: str = Header(None, alias="Idempotency-Key")
):
    """
    Create a payment and Stripe Checkout Session.
    
    This endpoint creates a payment transaction and returns a Stripe Checkout URL
    for the user to complete the payment.
    
    **Example Request:**
    ```json
    {
        "agent_id": "agent_001",
        "amount_cents": 1000,
        "currency": "usd",
        "purpose": "Test payment"
    }
    ```
    """
    try:
        # Generate idempotency key if not provided
        if not idempotency_key:
            request_data = {
                "agent_id": request.agent_id,
                "amount_cents": request.amount_cents,
                "currency": request.currency,
                "purpose": request.purpose,
                "metadata": request.metadata
            }
            idempotency_key = idempotency_service.get_idempotency_key(request_data)
        
        # Check for existing transaction
        existing_transaction = idempotency_service.check_idempotency(db, idempotency_key)
        if existing_transaction:
            # Create checkout session for existing transaction
            checkout_data = stripe_service.create_checkout_session(
                agent_account_id=existing_transaction.agent_account_id,
                amount_cents=existing_transaction.amount_cents,
                currency=existing_transaction.currency,
                metadata=existing_transaction.metadata
            )
            
            return PayResponse(
                payment_id=existing_transaction.id,
                status=existing_transaction.status,
                checkout_url=checkout_data['url'],
                amount_cents=existing_transaction.amount_cents,
                currency=existing_transaction.currency
            )
        
        # Get or create agent account
        agent_account = get_or_create_agent_account(
            db, request.agent_id, request.currency
        )
        
        # Create transaction
        transaction_id = str(uuid.uuid4())
        transaction = Transaction(
            id=transaction_id,
            type="pay",
            status="pending",
            agent_account_id=agent_account.id,
            amount_cents=request.amount_cents,
            currency=request.currency,
            purpose=request.purpose,
            metadata=request.metadata
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        # Store idempotency key
        idempotency_service.store_idempotency_key(db, idempotency_key, transaction_id)
        
        # Create Stripe Checkout Session
        checkout_data = stripe_service.create_checkout_session(
            agent_account_id=agent_account.id,
            amount_cents=request.amount_cents,
            currency=request.currency,
            metadata={
                **(request.metadata or {}),
                "transaction_id": transaction_id,
                "agent_id": request.agent_id
            }
        )
        
        # Update transaction with session ID
        transaction.external_ref = checkout_data['session_id']
        db.commit()
        
        logger.info(f"Created payment: {transaction_id} for agent: {request.agent_id}")
        
        return PayResponse(
            payment_id=transaction_id,
            status=transaction.status,
            checkout_url=checkout_data['url'],
            amount_cents=request.amount_cents,
            currency=request.currency
        )
        
    except Exception as e:
        logger.error(f"Error creating payment: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/request_payment", response_model=RequestPaymentResponse)
async def request_payment(
    request: RequestPaymentRequest,
    request_obj: Request,
    db: Session = Depends(get_db),
    idempotency_key: str = Header(None, alias="Idempotency-Key")
):
    """
    Request a payment from another party.
    
    This endpoint creates a payment request that can be shared with others
    to collect payments.
    """
    try:
        # Generate idempotency key if not provided
        if not idempotency_key:
            request_data = {
                "agent_id": request.agent_id,
                "amount_cents": request.amount_cents,
                "currency": request.currency,
                "memo": request.memo
            }
            idempotency_key = idempotency_service.get_idempotency_key(request_data)
        
        # Check for existing transaction
        existing_transaction = idempotency_service.check_idempotency(db, idempotency_key)
        if existing_transaction:
            # Create checkout session for existing transaction
            checkout_data = stripe_service.create_checkout_session(
                agent_account_id=existing_transaction.agent_account_id,
                amount_cents=existing_transaction.amount_cents,
                currency=existing_transaction.currency,
                metadata=existing_transaction.metadata
            )
            
            return RequestPaymentResponse(
                payment_id=existing_transaction.id,
                status=existing_transaction.status,
                checkout_url=checkout_data['url'],
                amount_cents=existing_transaction.amount_cents,
                currency=existing_transaction.currency
            )
        
        # Get or create agent account
        agent_account = get_or_create_agent_account(
            db, request.agent_id, request.currency
        )
        
        # Create transaction
        transaction_id = str(uuid.uuid4())
        transaction = Transaction(
            id=transaction_id,
            type="collect",
            status="pending",
            agent_account_id=agent_account.id,
            amount_cents=request.amount_cents,
            currency=request.currency,
            memo=request.memo
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        # Store idempotency key
        idempotency_service.store_idempotency_key(db, idempotency_key, transaction_id)
        
        # Create Stripe Checkout Session
        checkout_data = stripe_service.create_checkout_session(
            agent_account_id=agent_account.id,
            amount_cents=request.amount_cents,
            currency=request.currency,
            metadata={
                "transaction_id": transaction_id,
                "agent_id": request.agent_id,
                "memo": request.memo or ""
            }
        )
        
        # Update transaction with session ID
        transaction.external_ref = checkout_data['session_id']
        db.commit()
        
        logger.info(f"Created payment request: {transaction_id} for agent: {request.agent_id}")
        
        return RequestPaymentResponse(
            payment_id=transaction_id,
            status=transaction.status,
            checkout_url=checkout_data['url'],
            amount_cents=request.amount_cents,
            currency=request.currency
        )
        
    except Exception as e:
        logger.error(f"Error creating payment request: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/payout", response_model=PayoutResponse)
async def create_payout(
    request: PayoutRequest,
    request_obj: Request,
    db: Session = Depends(get_db),
    idempotency_key: str = Header(None, alias="Idempotency-Key")
):
    """
    Create a payout to withdraw funds.
    
    In the MVP, this simulates a payout by immediately marking it as succeeded
    and posting ledger entries. In production, this would integrate with
    Stripe Connect or other payout providers.
    """
    try:
        # Generate idempotency key if not provided
        if not idempotency_key:
            request_data = {
                "agent_id": request.agent_id,
                "amount_cents": request.amount_cents,
                "currency": request.currency
            }
            idempotency_key = idempotency_service.get_idempotency_key(request_data)
        
        # Check for existing transaction
        existing_transaction = idempotency_service.check_idempotency(db, idempotency_key)
        if existing_transaction:
            return PayoutResponse(
                payout_id=existing_transaction.id,
                status=existing_transaction.status,
                amount_cents=existing_transaction.amount_cents,
                currency=existing_transaction.currency
            )
        
        # Get agent account
        agent_account = get_or_create_agent_account(
            db, request.agent_id, request.currency
        )
        
        # Check sufficient funds
        if not check_sufficient_funds(db, agent_account.id, request.amount_cents):
            raise HTTPException(
                status_code=400,
                detail="Insufficient funds for payout"
            )
        
        # Create transaction
        transaction_id = str(uuid.uuid4())
        transaction = Transaction(
            id=transaction_id,
            type="payout",
            status="pending",
            agent_account_id=agent_account.id,
            amount_cents=request.amount_cents,
            currency=request.currency
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        # Store idempotency key
        idempotency_service.store_idempotency_key(db, idempotency_key, transaction_id)
        
        # Simulate payout processing (in production, this would be async)
        from ..ledger import get_or_create_platform_clearing_account, post_entries
        
        platform_account = get_or_create_platform_clearing_account(db, request.currency)
        
        # Post ledger entries (debit agent, credit platform)
        post_entries(
            db=db,
            transaction_id=transaction_id,
            debit_account_id=agent_account.id,
            credit_account_id=platform_account.id,
            amount_cents=request.amount_cents
        )
        
        # Mark as succeeded
        transaction.status = "succeeded"
        db.commit()
        
        logger.info(f"Created payout: {transaction_id} for agent: {request.agent_id}")
        
        return PayoutResponse(
            payout_id=transaction_id,
            status=transaction.status,
            amount_cents=request.amount_cents,
            currency=request.currency
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating payout: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
