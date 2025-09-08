#!/bin/bash

# Pailey Startup Script

set -e

echo "🚀 Starting Pailey Financial API..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp env.example .env
    echo "⚠️  Please edit .env with your Stripe credentials before continuing"
    echo "   Required: STRIPE_API_KEY and STRIPE_WEBHOOK_SECRET"
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Start services
echo "🐳 Starting Docker services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run migrations
echo "🗄️  Running database migrations..."
docker-compose exec backend python -m alembic upgrade head

echo "✅ Pailey is ready!"
echo ""
echo "📊 Dashboard: http://localhost:3000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🔗 API Base: http://localhost:8000"
echo ""
echo "🧪 To test with the demo agent:"
echo "   cd demo_agent && python agent.py"
echo ""
echo "📋 To view logs:"
echo "   docker-compose logs -f"
