"""Pydantic schemas for API request/response models."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, validator


class AccountResponse(BaseModel):
    """Account response schema."""
    
    id: str
    owner_type: str
    owner_id: str
    currency: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    """Transaction response schema."""
    
    id: str
    type: str
    external_ref: Optional[str] = None
    status: str
    agent_account_id: str
    amount_cents: int
    currency: str
    purpose: Optional[str] = None
    memo: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EntryResponse(BaseModel):
    """Entry response schema."""
    
    id: int
    transaction_id: str
    account_id: str
    direction: str
    amount_cents: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class BalanceResponse(BaseModel):
    """Balance response schema."""
    
    agent_id: str
    currency: str
    balance_cents: int
    balance_formatted: str


class PayRequest(BaseModel):
    """Payment request schema."""
    
    agent_id: str = Field(..., description="Agent identifier")
    amount_cents: int = Field(..., gt=0, description="Amount in cents")
    currency: str = Field(default="usd", description="Currency code")
    purpose: Optional[str] = Field(None, description="Payment purpose")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @validator("currency")
    def validate_currency(cls, v):
        """Validate currency code."""
        supported_currencies = ["usd", "eur", "gbp", "cad", "aud"]
        if v.lower() not in supported_currencies:
            raise ValueError(f"Currency {v} not supported. Supported: {supported_currencies}")
        return v.lower()


class PayResponse(BaseModel):
    """Payment response schema."""
    
    payment_id: str
    status: str
    checkout_url: str
    amount_cents: int
    currency: str


class RequestPaymentRequest(BaseModel):
    """Request payment schema."""
    
    agent_id: str = Field(..., description="Agent identifier")
    amount_cents: int = Field(..., gt=0, description="Amount in cents")
    currency: str = Field(default="usd", description="Currency code")
    memo: Optional[str] = Field(None, description="Payment memo")
    
    @validator("currency")
    def validate_currency(cls, v):
        """Validate currency code."""
        supported_currencies = ["usd", "eur", "gbp", "cad", "aud"]
        if v.lower() not in supported_currencies:
            raise ValueError(f"Currency {v} not supported. Supported: {supported_currencies}")
        return v.lower()


class RequestPaymentResponse(BaseModel):
    """Request payment response schema."""
    
    payment_id: str
    status: str
    checkout_url: str
    amount_cents: int
    currency: str


class PayoutRequest(BaseModel):
    """Payout request schema."""
    
    agent_id: str = Field(..., description="Agent identifier")
    amount_cents: int = Field(..., gt=0, description="Amount in cents")
    currency: str = Field(default="usd", description="Currency code")
    
    @validator("currency")
    def validate_currency(cls, v):
        """Validate currency code."""
        supported_currencies = ["usd", "eur", "gbp", "cad", "aud"]
        if v.lower() not in supported_currencies:
            raise ValueError(f"Currency {v} not supported. Supported: {supported_currencies}")
        return v.lower()


class PayoutResponse(BaseModel):
    """Payout response schema."""
    
    payout_id: str
    status: str
    amount_cents: int
    currency: str


class ErrorResponse(BaseModel):
    """Error response schema."""
    
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None


class WebhookEventResponse(BaseModel):
    """Webhook event response schema."""
    
    id: str
    provider: str
    payload_hash: str
    processed_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReconciliationResponse(BaseModel):
    """Reconciliation response schema."""
    
    status: str
    mismatches: List[Dict[str, Any]] = []
    checked_at: datetime

