#!/usr/bin/env python3
"""
Demo agent script for Pailey API.

This script demonstrates how an AI agent can interact with the Pailey API
to create payments, check balances, and handle payouts.
"""

import os
import sys
import time
import json
import requests
from typing import Dict, Any, Optional

# Add the backend directory to the Python path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    from backend.settings import settings
except ImportError:
    # Fallback if backend is not available
    class Settings:
        api_base_url = os.getenv('API_BASE_URL', 'http://localhost:8000')
    settings = Settings()


class PaileyAgent:
    """Demo AI agent for interacting with Pailey API."""
    
    def __init__(self, agent_id: str = "agent_001", api_base_url: Optional[str] = None):
        """
        Initialize the Pailey agent.
        
        Args:
            agent_id: Unique identifier for this agent
            api_base_url: Base URL for the Pailey API
        """
        self.agent_id = agent_id
        self.api_base_url = api_base_url or settings.api_base_url
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': f'PaileyAgent/{agent_id}'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make a request to the Pailey API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            **kwargs: Additional arguments for requests
        
        Returns:
            Response data as dictionary
        
        Raises:
            requests.RequestException: If the request fails
        """
        url = f"{self.api_base_url}{endpoint}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    print(f"Error details: {error_data}")
                except:
                    print(f"Error response: {e.response.text}")
            raise
    
    def get_balance(self, currency: str = "usd") -> Dict[str, Any]:
        """
        Get the current balance for this agent.
        
        Args:
            currency: Currency code
        
        Returns:
            Balance information
        """
        print(f"Getting balance for agent {self.agent_id}...")
        
        response = self._make_request(
            'GET',
            f'/v1/balance?agent_id={self.agent_id}&currency={currency}'
        )
        
        print(f"Current balance: {response['balance_formatted']}")
        return response
    
    def create_payment(
        self,
        amount_cents: int,
        currency: str = "usd",
        purpose: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a payment and get Stripe Checkout URL.
        
        Args:
            amount_cents: Amount in cents
            currency: Currency code
            purpose: Payment purpose
            metadata: Additional metadata
        
        Returns:
            Payment information including checkout URL
        """
        print(f"Creating payment of {amount_cents} cents ({currency})...")
        
        payment_data = {
            'agent_id': self.agent_id,
            'amount_cents': amount_cents,
            'currency': currency,
            'purpose': purpose,
            'metadata': metadata or {}
        }
        
        response = self._make_request('POST', '/v1/pay', json=payment_data)
        
        print(f"Payment created: {response['payment_id']}")
        print(f"Status: {response['status']}")
        print(f"Checkout URL: {response['checkout_url']}")
        
        return response
    
    def create_payout(
        self,
        amount_cents: int,
        currency: str = "usd"
    ) -> Dict[str, Any]:
        """
        Create a payout to withdraw funds.
        
        Args:
            amount_cents: Amount in cents
            currency: Currency code
        
        Returns:
            Payout information
        """
        print(f"Creating payout of {amount_cents} cents ({currency})...")
        
        payout_data = {
            'agent_id': self.agent_id,
            'amount_cents': amount_cents,
            'currency': currency
        }
        
        response = self._make_request('POST', '/v1/payout', json=payout_data)
        
        print(f"Payout created: {response['payout_id']}")
        print(f"Status: {response['status']}")
        
        return response
    
    def get_transactions(self, limit: int = 10) -> list[Dict[str, Any]]:
        """
        Get recent transactions for this agent.
        
        Args:
            limit: Maximum number of transactions to return
        
        Returns:
            List of transactions
        """
        print(f"Getting recent transactions for agent {self.agent_id}...")
        
        response = self._make_request(
            'GET',
            f'/v1/transactions?agent_id={self.agent_id}&limit={limit}'
        )
        
        print(f"Found {len(response)} transactions")
        return response
    
    def print_transaction_summary(self, transactions: list[Dict[str, Any]]) -> None:
        """Print a summary of transactions."""
        if not transactions:
            print("No transactions found.")
            return
        
        print("\nTransaction Summary:")
        print("-" * 80)
        print(f"{'ID':<12} {'Type':<8} {'Amount':<12} {'Status':<12} {'Created'}")
        print("-" * 80)
        
        for tx in transactions:
            amount = f"${tx['amount_cents'] / 100:.2f}"
            created = tx['created_at'][:19].replace('T', ' ')
            print(f"{tx['id'][:8]:<12} {tx['type']:<8} {amount:<12} {tx['status']:<12} {created}")
    
    def demo_workflow(self) -> None:
        """Run a complete demo workflow."""
        print("=" * 60)
        print("PAILEY AGENT DEMO")
        print("=" * 60)
        print(f"Agent ID: {self.agent_id}")
        print(f"API Base URL: {self.api_base_url}")
        print()
        
        try:
            # 1. Check initial balance
            print("1. Checking initial balance...")
            balance = self.get_balance()
            print()
            
            # 2. Create a payment
            print("2. Creating a test payment...")
            payment = self.create_payment(
                amount_cents=1000,  # $10.00
                purpose="Demo payment from AI agent",
                metadata={
                    "demo": True,
                    "agent_version": "1.0.0"
                }
            )
            print()
            
            # 3. Show checkout URL
            print("3. Payment created! To complete the payment:")
            print(f"   Open this URL in your browser: {payment['checkout_url']}")
            print("   Use test card: 4242 4242 4242 4242")
            print("   Any future expiry date and CVC")
            print()
            
            # 4. Wait for user to complete payment
            input("Press Enter after completing the payment in your browser...")
            print()
            
            # 5. Check updated balance
            print("4. Checking updated balance...")
            time.sleep(2)  # Give webhook time to process
            balance = self.get_balance()
            print()
            
            # 6. Show recent transactions
            print("5. Recent transactions:")
            transactions = self.get_transactions(limit=5)
            self.print_transaction_summary(transactions)
            print()
            
            # 7. Create a payout (if balance allows)
            if balance['balance_cents'] > 0:
                print("6. Creating a test payout...")
                payout_amount = min(500, balance['balance_cents'])  # $5.00 or available balance
                payout = self.create_payout(amount_cents=payout_amount)
                print()
                
                # 8. Check final balance
                print("7. Checking final balance...")
                time.sleep(1)
                final_balance = self.get_balance()
                print()
                
                # 9. Show final transactions
                print("8. Final transaction summary:")
                final_transactions = self.get_transactions(limit=10)
                self.print_transaction_summary(final_transactions)
            else:
                print("6. Skipping payout - insufficient balance")
            
            print("\n" + "=" * 60)
            print("DEMO COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            
        except Exception as e:
            print(f"\nDemo failed with error: {e}")
            print("Make sure the Pailey API is running and accessible.")
            return 1
        
        return 0


def main():
    """Main function to run the demo agent."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Pailey Demo Agent')
    parser.add_argument(
        '--agent-id',
        default='agent_001',
        help='Agent ID (default: agent_001)'
    )
    parser.add_argument(
        '--api-url',
        default=None,
        help='API base URL (default: from environment)'
    )
    parser.add_argument(
        '--balance-only',
        action='store_true',
        help='Only check balance and exit'
    )
    
    args = parser.parse_args()
    
    # Create agent
    agent = PaileyAgent(
        agent_id=args.agent_id,
        api_base_url=args.api_url
    )
    
    if args.balance_only:
        try:
            balance = agent.get_balance()
            print(f"Agent {agent.agent_id} balance: {balance['balance_formatted']}")
            return 0
        except Exception as e:
            print(f"Failed to get balance: {e}")
            return 1
    else:
        return agent.demo_workflow()


if __name__ == '__main__':
    sys.exit(main())
