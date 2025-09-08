"""Webhook API endpoints."""

import logging
from typing import Dict, Any, List

from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session

from ..db import get_db
from ..schemas import WebhookEventResponse, ReconciliationResponse
from ..services.stripe_svc import stripe_service
from ..services.recon import reconciliation_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Webhooks"])


@router.post("/webhook/stripe")
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db),
    stripe_signature: str = Header(..., alias="stripe-signature")
):
    """
    Handle Stripe webhook events.
    
    This endpoint receives webhook events from Stripe and processes them
    to update transaction statuses and post ledger entries.
    """
    try:
        # Get raw body
        body = await request.body()
        
        # Process webhook
        success = stripe_service.handle_webhook(db, body, stripe_signature)
        
        if success:
            return {"status": "success"}
        else:
            raise HTTPException(status_code=400, detail="Webhook processing failed")
            
    except Exception as e:
        logger.error(f"Error processing Stripe webhook: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/webhook/events", response_model=List[WebhookEventResponse])
async def get_webhook_events(
    provider: str = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get webhook event history.
    
    Returns a list of webhook events, optionally filtered by provider.
    """
    try:
        from ..models import WebhookEvent
        
        query = db.query(WebhookEvent)
        
        if provider:
            query = query.filter(WebhookEvent.provider == provider)
        
        events = query.order_by(WebhookEvent.created_at.desc()).limit(limit).all()
        
        logger.info(f"Retrieved {len(events)} webhook events")
        
        return events
        
    except Exception as e:
        logger.error(f"Error getting webhook events: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Internal endpoints for reconciliation
@router.get("/internal/recon", response_model=ReconciliationResponse)
async def run_reconciliation(
    hours_back: int = 24,
    db: Session = Depends(get_db)
):
    """
    Run reconciliation to check for mismatches between internal and external systems.
    
    This is an internal endpoint for development and monitoring purposes.
    """
    try:
        result = reconciliation_service.run_full_reconciliation(db, hours_back)
        
        return ReconciliationResponse(
            status=result['status'],
            mismatches=result['transaction_reconciliation']['mismatches'],
            checked_at=result['completed_at']
        )
        
    except Exception as e:
        logger.error(f"Error running reconciliation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/internal/recon/transactions")
async def reconcile_transactions(
    hours_back: int = 24,
    db: Session = Depends(get_db)
):
    """
    Reconcile transactions with Stripe.
    
    This is an internal endpoint for development and monitoring purposes.
    """
    try:
        result = reconciliation_service.reconcile_stripe_transactions(db, hours_back)
        return result
        
    except Exception as e:
        logger.error(f"Error reconciling transactions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/internal/recon/webhooks")
async def check_webhook_processing(
    hours_back: int = 24,
    db: Session = Depends(get_db)
):
    """
    Check for unprocessed webhook events.
    
    This is an internal endpoint for development and monitoring purposes.
    """
    try:
        result = reconciliation_service.check_webhook_processing(db, hours_back)
        return result
        
    except Exception as e:
        logger.error(f"Error checking webhook processing: {e}")
        raise HTTPException(status_code=500, detail=str(e))
