#!/usr/bin/env python3
"""
Test script to verify Pailey setup.

This script tests the basic functionality of the Pailey API
to ensure everything is working correctly.
"""

import os
import sys
import time
import requests
from typing import Dict, Any

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.settings import settings
    API_BASE_URL = settings.api_base_url
except ImportError:
    API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')


def test_api_health() -> bool:
    """Test if the API is responding."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API health check passed")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ API health check failed: {e}")
        return False


def test_create_agent() -> str:
    """Test creating an agent account."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/v1/accounts",
            params={
                "owner_type": "agent",
                "owner_id": "test_agent_setup",
                "currency": "usd"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Agent creation test passed")
            return "test_agent_setup"
        else:
            print(f"❌ Agent creation test failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Agent creation test failed: {e}")
        return None


def test_get_balance(agent_id: str) -> bool:
    """Test getting agent balance."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/v1/balance",
            params={"agent_id": agent_id, "currency": "usd"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Balance check test passed: {data['balance_formatted']}")
            return True
        else:
            print(f"❌ Balance check test failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Balance check test failed: {e}")
        return False


def test_create_payment(agent_id: str) -> bool:
    """Test creating a payment."""
    try:
        payment_data = {
            "agent_id": agent_id,
            "amount_cents": 100,
            "currency": "usd",
            "purpose": "Setup test payment"
        }
        
        response = requests.post(
            f"{API_BASE_URL}/v1/pay",
            json=payment_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Payment creation test passed: {data['payment_id']}")
            return True
        else:
            print(f"❌ Payment creation test failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Payment creation test failed: {e}")
        return False


def test_get_transactions(agent_id: str) -> bool:
    """Test getting transactions."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/v1/transactions",
            params={"agent_id": agent_id, "limit": 5},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Transaction retrieval test passed: {len(data)} transactions")
            return True
        else:
            print(f"❌ Transaction retrieval test failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Transaction retrieval test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🧪 Testing Pailey API Setup")
    print("=" * 40)
    print(f"API Base URL: {API_BASE_URL}")
    print()
    
    tests_passed = 0
    total_tests = 5
    
    # Test 1: API Health
    if test_api_health():
        tests_passed += 1
    
    print()
    
    # Test 2: Create Agent
    agent_id = test_create_agent()
    if agent_id:
        tests_passed += 1
    
    print()
    
    if agent_id:
        # Test 3: Get Balance
        if test_get_balance(agent_id):
            tests_passed += 1
        
        print()
        
        # Test 4: Create Payment
        if test_create_payment(agent_id):
            tests_passed += 1
        
        print()
        
        # Test 5: Get Transactions
        if test_get_transactions(agent_id):
            tests_passed += 1
    
    print()
    print("=" * 40)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Pailey is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the setup.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
