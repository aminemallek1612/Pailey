#!/usr/bin/env python3
"""
Seed script to create initial data.

Creates a platform clearing account and one demo agent account if not present.
"""

import os
import sys
import logging

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.db import SessionLocal
from backend.ledger import get_or_create_platform_clearing_account, get_or_create_agent_account

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_data():
    """Seed initial data."""
    db = SessionLocal()
    try:
        logger.info("Seeding initial data...")
        
        # Create platform clearing account
        platform_account = get_or_create_platform_clearing_account(db, "usd")
        logger.info(f"Platform clearing account: {platform_account.id}")
        
        # Create demo agent account
        demo_agent = get_or_create_agent_account(db, "agent_001", "usd")
        logger.info(f"Demo agent account: {demo_agent.id}")
        
        # Create additional test agents
        for i in range(2, 4):
            agent_id = f"agent_{i:03d}"
            agent = get_or_create_agent_account(db, agent_id, "usd")
            logger.info(f"Test agent account: {agent.id}")
        
        logger.info("Seeding completed successfully!")
        
    except Exception as e:
        logger.error(f"Seeding failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()

