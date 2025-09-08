#!/bin/bash

# Test runner script

set -e

echo "🧪 Running Pailey test suite..."

# Change to backend directory
cd backend

# Run pytest with verbose output and coverage
echo "Running unit and integration tests..."
pytest -v --cov=. --cov-report=term-missing --cov-report=html

echo "✅ All tests completed!"
echo "Coverage report generated in htmlcov/index.html"
