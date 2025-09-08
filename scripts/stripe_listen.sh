#!/bin/bash

# Stripe webhook forwarding script

set -e

API_BASE_URL=${API_BASE_URL:-"http://localhost:8000"}
WEBHOOK_ENDPOINT="$API_BASE_URL/v1/webhook/stripe"

echo "🔗 Starting Stripe webhook forwarding..."
echo "Forwarding to: $WEBHOOK_ENDPOINT"
echo

# Check if Stripe CLI is installed
if ! command -v stripe &> /dev/null; then
    echo "❌ Stripe CLI is not installed."
    echo "Please install it from: https://stripe.com/docs/stripe-cli"
    exit 1
fi

# Check if user is logged in
if ! stripe config --list &> /dev/null; then
    echo "❌ Not logged in to Stripe CLI."
    echo "Please run: stripe login"
    exit 1
fi

echo "✅ Stripe CLI is ready"
echo "Starting webhook forwarding..."
echo "Press Ctrl+C to stop"
echo

# Start webhook forwarding
stripe listen --forward-to "$WEBHOOK_ENDPOINT"

