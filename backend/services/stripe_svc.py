"""Stripe service for payment processing."""

import logging
from typing import Dict, Any, Optional

import stripe
from sqlalchemy.orm import Session

from ..models import Transaction, WebhookEvent
from ..ledger import get_or_create_platform_clearing_account, get_or_create_agent_account, post_entries
from ..settings import settings

logger = logging.getLogger(__name__)

# Configure Stripe
stripe.api_key = settings.stripe_api_key


class StripeService:
    """Stripe payment service."""
    
    def __init__(self):
        """Initialize Stripe service."""
        self.api_key = settings.stripe_api_key
        self.webhook_secret = settings.stripe_webhook_secret
    
    def create_checkout_session(
        self,
        agent_account_id: str,
        amount_cents: int,
        currency: str = "usd",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create Stripe Checkout Session.
        
        Args:
            agent_account_id: Agent account ID
            amount_cents: Amount in cents
            currency: Currency code
            metadata: Additional metadata
        
        Returns:
            Dictionary with session_id and url
        """
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': currency,
                        'product_data': {
                            'name': 'Payment',
                        },
                        'unit_amount': amount_cents,
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=f"{settings.api_base_url}/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.api_base_url}/cancel",
                metadata={
                    'agent_account_id': agent_account_id,
                    'amount_cents': str(amount_cents),
                    'currency': currency,
                    **(metadata or {})
                }
            )
            
            logger.info(f"Created checkout session: {session.id}")
            
            return {
                'session_id': session.id,
                'url': session.url
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating checkout session: {e}")
            raise Exception(f"Failed to create checkout session: {str(e)}")
    
    def handle_webhook(self, db: Session, payload: bytes, signature: str) -> bool:
        """
        Handle Stripe webhook events.
        
        Args:
            db: Database session
            payload: Raw webhook payload
            signature: Stripe signature header
        
        Returns:
            True if webhook was processed successfully
        """
        try:
            # Verify webhook signature
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            
            # Check if we've already processed this event
            existing_event = db.query(WebhookEvent).filter(
                WebhookEvent.id == event['id']
            ).first()
            
            if existing_event:
                logger.info(f"Webhook event {event['id']} already processed")
                return True
            
            # Store webhook event
            webhook_event = WebhookEvent(
                id=event['id'],
                provider='stripe',
                payload_hash=hash(payload.decode())
            )
            db.add(webhook_event)
            
            # Process event
            if event['type'] == 'checkout.session.completed':
                self._handle_checkout_completed(db, event)
            elif event['type'] == 'payment_intent.succeeded':
                self._handle_payment_succeeded(db, event)
            elif event['type'] == 'payment_intent.payment_failed':
                self._handle_payment_failed(db, event)
            else:
                logger.info(f"Unhandled webhook event type: {event['type']}")
            
            # Mark as processed
            webhook_event.processed_at = db.query(WebhookEvent).filter(
                WebhookEvent.id == event['id']
            ).first().created_at
            
            db.commit()
            logger.info(f"Processed webhook event: {event['id']}")
            return True
            
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid webhook signature: {e}")
            raise Exception("Invalid webhook signature")
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            db.rollback()
            raise
    
    def _handle_checkout_completed(self, db: Session, event: Dict[str, Any]) -> None:
        """Handle checkout.session.completed event."""
        session_data = event['data']['object']
        session_id = session_data['id']
        
        # Find transaction by session ID
        transaction = db.query(Transaction).filter(
            Transaction.external_ref == session_id
        ).first()
        
        if not transaction:
            logger.error(f"Transaction not found for session: {session_id}")
            return
        
        if transaction.status != 'pending':
            logger.warning(f"Transaction {transaction.id} already processed")
            return
        
        # Update transaction status
        transaction.status = 'succeeded'
        transaction.external_ref = session_data.get('payment_intent', session_id)
        
        # Post ledger entries
        agent_account = get_or_create_agent_account(
            db, transaction.agent_account_id.split('_')[1], transaction.currency
        )
        platform_account = get_or_create_platform_clearing_account(
            db, transaction.currency
        )
        
        post_entries(
            db=db,
            transaction_id=transaction.id,
            debit_account_id=platform_account.id,
            credit_account_id=agent_account.id,
            amount_cents=transaction.amount_cents
        )
        
        logger.info(f"Payment completed for transaction: {transaction.id}")
    
    def _handle_payment_succeeded(self, db: Session, event: Dict[str, Any]) -> None:
        """Handle payment_intent.succeeded event."""
        payment_intent = event['data']['object']
        payment_intent_id = payment_intent['id']
        
        # Find transaction by payment intent ID
        transaction = db.query(Transaction).filter(
            Transaction.external_ref == payment_intent_id
        ).first()
        
        if not transaction:
            logger.error(f"Transaction not found for payment intent: {payment_intent_id}")
            return
        
        if transaction.status != 'pending':
            logger.warning(f"Transaction {transaction.id} already processed")
            return
        
        # Update transaction status
        transaction.status = 'succeeded'
        
        # Post ledger entries
        agent_account = get_or_create_agent_account(
            db, transaction.agent_account_id.split('_')[1], transaction.currency
        )
        platform_account = get_or_create_platform_clearing_account(
            db, transaction.currency
        )
        
        post_entries(
            db=db,
            transaction_id=transaction.id,
            debit_account_id=platform_account.id,
            credit_account_id=agent_account.id,
            amount_cents=transaction.amount_cents
        )
        
        logger.info(f"Payment succeeded for transaction: {transaction.id}")
    
    def _handle_payment_failed(self, db: Session, event: Dict[str, Any]) -> None:
        """Handle payment_intent.payment_failed event."""
        payment_intent = event['data']['object']
        payment_intent_id = payment_intent['id']
        
        # Find transaction by payment intent ID
        transaction = db.query(Transaction).filter(
            Transaction.external_ref == payment_intent_id
        ).first()
        
        if not transaction:
            logger.error(f"Transaction not found for payment intent: {payment_intent_id}")
            return
        
        # Update transaction status
        transaction.status = 'failed'
        
        logger.info(f"Payment failed for transaction: {transaction.id}")


# Global service instance
stripe_service = StripeService()

