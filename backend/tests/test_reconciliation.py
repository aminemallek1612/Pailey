"""Tests for reconciliation functionality."""

import pytest
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session

from backend.models import Transaction, WebhookEvent
from backend.services.recon import reconciliation_service


def test_reconcile_stripe_transactions_no_mismatches(db_session: Session):
    """Test reconciliation with no mismatches."""
    # Create a test transaction
    transaction = Transaction(
        id="test_transaction",
        type="pay",
        status="succeeded",
        external_ref="pi_test_payment_intent",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    db_session.add(transaction)
    db_session.commit()
    
    # Mock Stripe API response
    mock_payment_intent = Mock()
    mock_payment_intent.status = "succeeded"
    
    with patch('stripe.PaymentIntent.retrieve', return_value=mock_payment_intent):
        result = reconciliation_service.reconcile_stripe_transactions(db_session, 24)
    
    assert result['status'] == 'completed'
    assert result['checked_count'] == 1
    assert len(result['mismatches']) == 0


def test_reconcile_stripe_transactions_with_mismatch(db_session: Session):
    """Test reconciliation with status mismatch."""
    # Create a test transaction with wrong status
    transaction = Transaction(
        id="test_transaction",
        type="pay",
        status="pending",  # Wrong status
        external_ref="pi_test_payment_intent",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    db_session.add(transaction)
    db_session.commit()
    
    # Mock Stripe API response showing succeeded
    mock_payment_intent = Mock()
    mock_payment_intent.status = "succeeded"
    
    with patch('stripe.PaymentIntent.retrieve', return_value=mock_payment_intent):
        result = reconciliation_service.reconcile_stripe_transactions(db_session, 24)
    
    assert result['status'] == 'completed'
    assert result['checked_count'] == 1
    assert len(result['mismatches']) == 1
    
    mismatch = result['mismatches'][0]
    assert mismatch['transaction_id'] == "test_transaction"
    assert mismatch['internal_status'] == "pending"
    assert mismatch['stripe_status'] == "succeeded"
    assert mismatch['expected_status'] == "succeeded"


def test_check_webhook_processing(db_session: Session):
    """Test checking for unprocessed webhook events."""
    # Create processed webhook event
    processed_event = WebhookEvent(
        id="evt_processed",
        provider="stripe",
        payload_hash="hash1",
        processed_at=db_session.query(WebhookEvent).first().created_at if db_session.query(WebhookEvent).first() else None
    )
    db_session.add(processed_event)
    
    # Create unprocessed webhook event
    unprocessed_event = WebhookEvent(
        id="evt_unprocessed",
        provider="stripe",
        payload_hash="hash2",
        processed_at=None
    )
    db_session.add(unprocessed_event)
    db_session.commit()
    
    result = reconciliation_service.check_webhook_processing(db_session, 24)
    
    assert result['status'] == 'completed'
    assert result['unprocessed_count'] == 1
    assert len(result['unprocessed_events']) == 1
    assert result['unprocessed_events'][0]['id'] == "evt_unprocessed"


def test_run_full_reconciliation(db_session: Session):
    """Test full reconciliation process."""
    # Create test data
    transaction = Transaction(
        id="test_transaction",
        type="pay",
        status="succeeded",
        external_ref="pi_test_payment_intent",
        agent_account_id="agent_test_usd",
        amount_cents=1000,
        currency="usd"
    )
    db_session.add(transaction)
    
    unprocessed_event = WebhookEvent(
        id="evt_unprocessed",
        provider="stripe",
        payload_hash="hash1",
        processed_at=None
    )
    db_session.add(unprocessed_event)
    db_session.commit()
    
    # Mock Stripe API
    mock_payment_intent = Mock()
    mock_payment_intent.status = "succeeded"
    
    with patch('stripe.PaymentIntent.retrieve', return_value=mock_payment_intent):
        result = reconciliation_service.run_full_reconciliation(db_session, 24)
    
    assert result['status'] == 'completed'
    assert 'transaction_reconciliation' in result
    assert 'webhook_check' in result
    assert result['total_mismatches'] >= 0

