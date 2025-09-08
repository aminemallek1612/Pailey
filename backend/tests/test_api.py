"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_create_payment(client: TestClient, sample_transaction_data):
    """Test creating a payment."""
    response = client.post("/v1/pay", json=sample_transaction_data)
    
    # Should return 200 with payment details
    assert response.status_code == 200
    data = response.json()
    
    assert "payment_id" in data
    assert "status" in data
    assert "checkout_url" in data
    assert data["amount_cents"] == sample_transaction_data["amount_cents"]
    assert data["currency"] == sample_transaction_data["currency"]


def test_create_payment_invalid_currency(client: TestClient):
    """Test creating a payment with invalid currency."""
    data = {
        "agent_id": "test_agent",
        "amount_cents": 1000,
        "currency": "invalid_currency"
    }
    
    response = client.post("/v1/pay", json=data)
    assert response.status_code == 422  # Validation error


def test_create_payment_negative_amount(client: TestClient):
    """Test creating a payment with negative amount."""
    data = {
        "agent_id": "test_agent",
        "amount_cents": -1000,
        "currency": "usd"
    }
    
    response = client.post("/v1/pay", json=data)
    assert response.status_code == 422  # Validation error


def test_get_balance(client: TestClient, sample_agent_id):
    """Test getting agent balance."""
    response = client.get(f"/v1/balance?agent_id={sample_agent_id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["agent_id"] == sample_agent_id
    assert "balance_cents" in data
    assert "balance_formatted" in data
    assert data["balance_cents"] == 0  # Initial balance


def test_get_transactions(client: TestClient, sample_agent_id):
    """Test getting agent transactions."""
    response = client.get(f"/v1/transactions?agent_id={sample_agent_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_payout(client: TestClient, sample_agent_id):
    """Test creating a payout."""
    data = {
        "agent_id": sample_agent_id,
        "amount_cents": 1000,
        "currency": "usd"
    }
    
    response = client.post("/v1/payout", json=data)
    
    # Should fail due to insufficient funds
    assert response.status_code == 400
    error_data = response.json()
    assert "Insufficient funds" in error_data["detail"]


def test_create_account(client: TestClient):
    """Test creating an account."""
    response = client.post(
        "/v1/accounts",
        params={
            "owner_type": "agent",
            "owner_id": "test_agent_002",
            "currency": "usd"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["owner_type"] == "agent"
    assert data["owner_id"] == "test_agent_002"
    assert data["currency"] == "usd"


def test_create_account_invalid_type(client: TestClient):
    """Test creating an account with invalid owner type."""
    response = client.post(
        "/v1/accounts",
        params={
            "owner_type": "invalid_type",
            "owner_id": "test_agent",
            "currency": "usd"
        }
    )
    
    assert response.status_code == 400


def test_idempotency(client: TestClient, sample_transaction_data):
    """Test idempotency of payment creation."""
    # Create first payment
    response1 = client.post("/v1/pay", json=sample_transaction_data)
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Create second payment with same data
    response2 = client.post("/v1/pay", json=sample_transaction_data)
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Should return same payment ID (idempotent)
    assert data1["payment_id"] == data2["payment_id"]


def test_idempotency_with_header(client: TestClient, sample_transaction_data):
    """Test idempotency with explicit idempotency key header."""
    headers = {"Idempotency-Key": "test-key-123"}
    
    # Create first payment
    response1 = client.post(
        "/v1/pay", 
        json=sample_transaction_data, 
        headers=headers
    )
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Create second payment with same idempotency key
    response2 = client.post(
        "/v1/pay", 
        json=sample_transaction_data, 
        headers=headers
    )
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Should return same payment ID (idempotent)
    assert data1["payment_id"] == data2["payment_id"]

