"""Reconciliation service for verifying transaction statuses."""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any

import stripe
from sqlalchemy.orm import Session

from ..models import Transaction, WebhookEvent
from ..settings import settings

logger = logging.getLogger(__name__)


class ReconciliationService:
    """Service for reconciling internal and external transaction statuses."""
    
    def __init__(self):
        """Initialize reconciliation service."""
        self.stripe_api_key = settings.stripe_api_key
    
    def reconcile_stripe_transactions(
        self,
        db: Session,
        hours_back: int = 24
    ) -> Dict[str, Any]:
        """
        Reconcile internal transactions with Stripe.
        
        Args:
            db: Database session
            hours_back: Hours to look back for reconciliation
        
        Returns:
            Reconciliation results
        """
        mismatches = []
        checked_count = 0
        
        # Get transactions from the last N hours
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
        
        transactions = db.query(Transaction).filter(
            Transaction.created_at >= cutoff_time,
            Transaction.external_ref.isnot(None)
        ).all()
        
        logger.info(f"Reconciling {len(transactions)} transactions")
        
        for transaction in transactions:
            checked_count += 1
            
            try:
                # Check Stripe payment intent status
                if transaction.external_ref.startswith('pi_'):
                    # Payment intent ID
                    payment_intent = stripe.PaymentIntent.retrieve(
                        transaction.external_ref,
                        api_key=self.stripe_api_key
                    )
                    
                    stripe_status = payment_intent.status
                    internal_status = transaction.status
                    
                    # Map Stripe status to internal status
                    if stripe_status == 'succeeded':
                        expected_status = 'succeeded'
                    elif stripe_status in ['requires_payment_method', 'requires_confirmation', 'requires_action']:
                        expected_status = 'pending'
                    elif stripe_status == 'canceled':
                        expected_status = 'failed'
                    else:
                        expected_status = 'failed'
                    
                    if internal_status != expected_status:
                        mismatch = {
                            'transaction_id': transaction.id,
                            'external_ref': transaction.external_ref,
                            'internal_status': internal_status,
                            'stripe_status': stripe_status,
                            'expected_status': expected_status,
                            'amount_cents': transaction.amount_cents,
                            'currency': transaction.currency,
                            'created_at': transaction.created_at.isoformat()
                        }
                        mismatches.append(mismatch)
                        
                        logger.warning(
                            f"Status mismatch for transaction {transaction.id}: "
                            f"internal={internal_status}, stripe={stripe_status}"
                        )
                
                elif transaction.external_ref.startswith('cs_'):
                    # Checkout session ID
                    session = stripe.checkout.Session.retrieve(
                        transaction.external_ref,
                        api_key=self.stripe_api_key
                    )
                    
                    if session.payment_status == 'paid':
                        expected_status = 'succeeded'
                    elif session.payment_status == 'unpaid':
                        expected_status = 'pending'
                    else:
                        expected_status = 'failed'
                    
                    if transaction.status != expected_status:
                        mismatch = {
                            'transaction_id': transaction.id,
                            'external_ref': transaction.external_ref,
                            'internal_status': transaction.status,
                            'stripe_status': session.payment_status,
                            'expected_status': expected_status,
                            'amount_cents': transaction.amount_cents,
                            'currency': transaction.currency,
                            'created_at': transaction.created_at.isoformat()
                        }
                        mismatches.append(mismatch)
                        
                        logger.warning(
                            f"Status mismatch for transaction {transaction.id}: "
                            f"internal={transaction.status}, stripe={session.payment_status}"
                        )
                
            except stripe.error.StripeError as e:
                logger.error(f"Error checking Stripe for transaction {transaction.id}: {e}")
                mismatch = {
                    'transaction_id': transaction.id,
                    'external_ref': transaction.external_ref,
                    'internal_status': transaction.status,
                    'stripe_status': 'error',
                    'error': str(e),
                    'amount_cents': transaction.amount_cents,
                    'currency': transaction.currency,
                    'created_at': transaction.created_at.isoformat()
                }
                mismatches.append(mismatch)
        
        result = {
            'status': 'completed',
            'checked_count': checked_count,
            'mismatches': mismatches,
            'checked_at': datetime.utcnow().isoformat()
        }
        
        logger.info(
            f"Reconciliation completed: {checked_count} checked, "
            f"{len(mismatches)} mismatches found"
        )
        
        return result
    
    def check_webhook_processing(
        self,
        db: Session,
        hours_back: int = 24
    ) -> Dict[str, Any]:
        """
        Check for unprocessed webhook events.
        
        Args:
            db: Database session
            hours_back: Hours to look back
        
        Returns:
            Webhook processing results
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
        
        unprocessed_events = db.query(WebhookEvent).filter(
            WebhookEvent.created_at >= cutoff_time,
            WebhookEvent.processed_at.is_(None)
        ).all()
        
        result = {
            'status': 'completed',
            'unprocessed_count': len(unprocessed_events),
            'unprocessed_events': [
                {
                    'id': event.id,
                    'provider': event.provider,
                    'created_at': event.created_at.isoformat()
                }
                for event in unprocessed_events
            ],
            'checked_at': datetime.utcnow().isoformat()
        }
        
        logger.info(f"Webhook check completed: {len(unprocessed_events)} unprocessed events")
        
        return result
    
    def run_full_reconciliation(
        self,
        db: Session,
        hours_back: int = 24
    ) -> Dict[str, Any]:
        """
        Run full reconciliation including transactions and webhooks.
        
        Args:
            db: Database session
            hours_back: Hours to look back
        
        Returns:
            Full reconciliation results
        """
        logger.info("Starting full reconciliation")
        
        # Reconcile transactions
        transaction_results = self.reconcile_stripe_transactions(db, hours_back)
        
        # Check webhook processing
        webhook_results = self.check_webhook_processing(db, hours_back)
        
        # Combine results
        result = {
            'status': 'completed',
            'transaction_reconciliation': transaction_results,
            'webhook_check': webhook_results,
            'total_mismatches': (
                len(transaction_results['mismatches']) +
                webhook_results['unprocessed_count']
            ),
            'completed_at': datetime.utcnow().isoformat()
        }
        
        logger.info(f"Full reconciliation completed: {result['total_mismatches']} total issues")
        
        return result


# Global service instance
reconciliation_service = ReconciliationService()

