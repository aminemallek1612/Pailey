#!/bin/bash

# End-to-end smoke test script

set -e

API_BASE_URL=${API_BASE_URL:-"http://localhost:8000"}
AGENT_ID="agent_001"

echo "🧪 Running Pailey smoke test..."
echo "API Base URL: $API_BASE_URL"
echo "Agent ID: $AGENT_ID"
echo

# Test 1: Health check
echo "1. Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s "$API_BASE_URL/health")
echo "Health response: $HEALTH_RESPONSE"

if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
    echo "✅ Health check passed"
else
    echo "❌ Health check failed"
    exit 1
fi
echo

# Test 2: Get initial balance
echo "2. Getting initial balance..."
INITIAL_BALANCE=$(curl -s "$API_BASE_URL/v1/balance?agent_id=$AGENT_ID&currency=usd" | jq -r '.balance_cents')
echo "Initial balance: $INITIAL_BALANCE cents"
echo

# Test 3: Create payment
echo "3. Creating test payment..."
PAYMENT_RESPONSE=$(curl -s -X POST "$API_BASE_URL/v1/pay" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: smoke-test-$(date +%s)" \
    -d "{
        \"agent_id\": \"$AGENT_ID\",
        \"amount_cents\": 1000,
        \"currency\": \"usd\",
        \"purpose\": \"Smoke test payment\"
    }")

echo "Payment response: $PAYMENT_RESPONSE"

PAYMENT_ID=$(echo "$PAYMENT_RESPONSE" | jq -r '.payment_id')
CHECKOUT_URL=$(echo "$PAYMENT_RESPONSE" | jq -r '.checkout_url')
STATUS=$(echo "$PAYMENT_RESPONSE" | jq -r '.status')

if [ "$STATUS" = "pending" ] && [ "$PAYMENT_ID" != "null" ] && [ "$CHECKOUT_URL" != "null" ]; then
    echo "✅ Payment creation passed"
    echo "Payment ID: $PAYMENT_ID"
    echo "Checkout URL: $CHECKOUT_URL"
else
    echo "❌ Payment creation failed"
    exit 1
fi
echo

# Test 4: Test idempotency
echo "4. Testing idempotency..."
IDEMPOTENT_RESPONSE=$(curl -s -X POST "$API_BASE_URL/v1/pay" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: smoke-test-$(date +%s)" \
    -d "{
        \"agent_id\": \"$AGENT_ID\",
        \"amount_cents\": 1000,
        \"currency\": \"usd\",
        \"purpose\": \"Smoke test payment\"
    }")

IDEMPOTENT_PAYMENT_ID=$(echo "$IDEMPOTENT_RESPONSE" | jq -r '.payment_id')

if [ "$PAYMENT_ID" = "$IDEMPOTENT_PAYMENT_ID" ]; then
    echo "✅ Idempotency test passed"
else
    echo "❌ Idempotency test failed"
    exit 1
fi
echo

# Test 5: Manual payment completion
echo "5. Manual payment completion required..."
echo "Please complete the payment at: $CHECKOUT_URL"
echo "Use test card: 4242 4242 4242 4242"
echo "Any future expiry date and CVC"
echo
read -p "Press Enter after completing the payment..."

# Wait for webhook processing
echo "Waiting for webhook processing..."
sleep 5

# Test 6: Check updated balance
echo "6. Checking updated balance..."
UPDATED_BALANCE=$(curl -s "$API_BASE_URL/v1/balance?agent_id=$AGENT_ID&currency=usd" | jq -r '.balance_cents')
echo "Updated balance: $UPDATED_BALANCE cents"

if [ "$UPDATED_BALANCE" -gt "$INITIAL_BALANCE" ]; then
    echo "✅ Balance update test passed"
else
    echo "❌ Balance update test failed"
    echo "Expected balance to increase from $INITIAL_BALANCE to > $INITIAL_BALANCE"
    exit 1
fi
echo

# Test 7: Create payout
echo "7. Creating test payout..."
PAYOUT_RESPONSE=$(curl -s -X POST "$API_BASE_URL/v1/payout" \
    -H "Content-Type: application/json" \
    -H "Idempotency-Key: smoke-payout-$(date +%s)" \
    -d "{
        \"agent_id\": \"$AGENT_ID\",
        \"amount_cents\": 500,
        \"currency\": \"usd\"
    }")

PAYOUT_ID=$(echo "$PAYOUT_RESPONSE" | jq -r '.payout_id')
PAYOUT_STATUS=$(echo "$PAYOUT_RESPONSE" | jq -r '.status')

if [ "$PAYOUT_STATUS" = "succeeded" ] && [ "$PAYOUT_ID" != "null" ]; then
    echo "✅ Payout creation passed"
    echo "Payout ID: $PAYOUT_ID"
else
    echo "❌ Payout creation failed"
    echo "Response: $PAYOUT_RESPONSE"
    exit 1
fi
echo

# Test 8: Check final balance
echo "8. Checking final balance..."
FINAL_BALANCE=$(curl -s "$API_BASE_URL/v1/balance?agent_id=$AGENT_ID&currency=usd" | jq -r '.balance_cents')
echo "Final balance: $FINAL_BALANCE cents"

if [ "$FINAL_BALANCE" -lt "$UPDATED_BALANCE" ]; then
    echo "✅ Payout balance test passed"
else
    echo "❌ Payout balance test failed"
    echo "Expected balance to decrease from $UPDATED_BALANCE to < $UPDATED_BALANCE"
    exit 1
fi
echo

# Test 9: Get transactions
echo "9. Getting transaction history..."
TRANSACTIONS_RESPONSE=$(curl -s "$API_BASE_URL/v1/transactions?agent_id=$AGENT_ID&limit=5")
TRANSACTION_COUNT=$(echo "$TRANSACTIONS_RESPONSE" | jq '. | length')

if [ "$TRANSACTION_COUNT" -gt 0 ]; then
    echo "✅ Transaction history test passed"
    echo "Found $TRANSACTION_COUNT transactions"
else
    echo "❌ Transaction history test failed"
    exit 1
fi
echo

echo "🎉 All smoke tests passed!"
echo "Summary:"
echo "  - Health check: ✅"
echo "  - Payment creation: ✅"
echo "  - Idempotency: ✅"
echo "  - Balance update: ✅"
echo "  - Payout creation: ✅"
echo "  - Transaction history: ✅"
