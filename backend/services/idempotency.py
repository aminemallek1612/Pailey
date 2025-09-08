"""Idempotency service for preventing duplicate operations."""

import hashlib
import json
import logging
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from ..models import IdempotencyKey, Transaction

logger = logging.getLogger(__name__)


class IdempotencyService:
    """Service for handling idempotency keys."""
    
    def get_idempotency_key(self, request_data: Dict[str, Any]) -> str:
        """
        Generate idempotency key from request data.
        
        Args:
            request_data: Request data dictionary
        
        Returns:
            Idempotency key string
        """
        # Sort keys to ensure consistent hashing
        sorted_data = json.dumps(request_data, sort_keys=True)
        return hashlib.sha256(sorted_data.encode()).hexdigest()
    
    def check_idempotency(
        self,
        db: Session,
        idempotency_key: str
    ) -> Optional[Transaction]:
        """
        Check if idempotency key exists and return existing transaction.
        
        Args:
            db: Database session
            idempotency_key: Idempotency key
        
        Returns:
            Existing transaction if found, None otherwise
        """
        existing_key = db.query(IdempotencyKey).filter(
            IdempotencyKey.key == idempotency_key
        ).first()
        
        if existing_key:
            transaction = db.query(Transaction).filter(
                Transaction.id == existing_key.transaction_id
            ).first()
            
            if transaction:
                logger.info(f"Idempotency key found: {idempotency_key} -> {transaction.id}")
                return transaction
        
        return None
    
    def store_idempotency_key(
        self,
        db: Session,
        idempotency_key: str,
        transaction_id: str
    ) -> None:
        """
        Store idempotency key mapping.
        
        Args:
            db: Database session
            idempotency_key: Idempotency key
            transaction_id: Transaction ID
        """
        idempotency_record = IdempotencyKey(
            key=idempotency_key,
            transaction_id=transaction_id
        )
        
        db.add(idempotency_record)
        db.commit()
        
        logger.info(f"Stored idempotency key: {idempotency_key} -> {transaction_id}")
    
    def process_with_idempotency(
        self,
        db: Session,
        idempotency_key: str,
        operation_func,
        *args,
        **kwargs
    ) -> Transaction:
        """
        Process operation with idempotency check.
        
        Args:
            db: Database session
            idempotency_key: Idempotency key
            operation_func: Function to execute if not idempotent
            *args: Arguments for operation function
            **kwargs: Keyword arguments for operation function
        
        Returns:
            Transaction (existing or new)
        """
        # Check for existing transaction
        existing_transaction = self.check_idempotency(db, idempotency_key)
        
        if existing_transaction:
            return existing_transaction
        
        # Execute operation
        transaction = operation_func(*args, **kwargs)
        
        # Store idempotency key
        self.store_idempotency_key(db, idempotency_key, transaction.id)
        
        return transaction


# Global service instance
idempotency_service = IdempotencyService()

