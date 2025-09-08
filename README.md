# Pailey - Financial API for AI Agents

A minimal but production-quality MVP for a financial API that lets AI agents move money without custody. Built with FastAPI, PostgreSQL, SQLAlchemy, Stripe, and React.

## Features

- **Double-Entry Bookkeeping**: Full ledger system with proper accounting principles
- **Stripe Integration**: Secure payment processing with webhook handling
- **Idempotency**: Prevents duplicate operations with idempotency keys
- **Reconciliation**: Automated reconciliation with external payment providers
- **React Dashboard**: Modern web interface for monitoring and testing
- **Comprehensive Testing**: Full test suite with pytest
- **Docker Support**: Easy deployment with Docker Compose

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │   FastAPI Backend│    │   PostgreSQL    │
│                 │    │                 │    │                 │
│  - Dashboard    │◄──►│  - Payments API │◄──►│  - Accounts     │
│  - Transactions │    │  - Balances API │    │  - Transactions │
│  - Webhooks     │    │  - Webhooks API │    │  - Ledger       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │     Stripe      │
                       │                 │
                       │  - Checkout     │
                       │  - Webhooks     │
                       │  - Test Mode    │
                       └─────────────────┘
```

## Quickstart

### Prerequisites

- Docker and Docker Compose
- Stripe account (for test mode)
- Python 3.9+ (for local development)
- Node.js 18+ (for frontend development)

### 1. Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd Pailey

# Create environment file
make setup

# Edit .env with your Stripe credentials
# Required: STRIPE_API_KEY and STRIPE_WEBHOOK_SECRET
```

### 2. Start Database and Run Migrations

```bash
make db
```

### 3. Start Development Environment

```bash
make dev
```

This will start:
- PostgreSQL database on port 5432
- FastAPI backend on port 8000 (with hot reload)
- React frontend on port 3000 (with hot reload)

### 4. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **React Dashboard**: http://localhost:3000
- **API Base URL**: http://localhost:8000

### 5. Run Tests

```bash
# Run all tests with coverage
make test

# Run end-to-end smoke test
make smoke
```

### 6. Test with Stripe Webhooks

```bash
# In a separate terminal, start webhook forwarding
make stripe_listen
```

### 7. Test with Demo Agent

```bash
# Run the demo agent
make demo

# Or check balance only
make demo-balance
```

### 8. Run Reconciliation

```bash
# Trigger reconciliation job
make recon
```

### Stripe Test Cards

Use these test card numbers in Stripe Checkout:

- **Success**: `4242 4242 4242 4242`
- **Decline**: `4000 0000 0000 0002`
- **Insufficient Funds**: `4000 0000 0000 9995`

Use any future expiry date and any 3-digit CVC.

### Troubleshooting

**Webhook Issues:**
- Ensure Stripe CLI is installed: `stripe --version`
- Login to Stripe: `stripe login`
- Check webhook endpoint: `make stripe_listen`

**Database Issues:**
- Reset database: `make reset-db`
- Check logs: `make logs`

**API Issues:**
- Check health: `make health`
- View logs: `make logs-backend`

## Quick Start (Legacy)

### Prerequisites

- Docker and Docker Compose
- Stripe account (for test mode)
- Python 3.9+ (for local development)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd Pailey
cp env.example .env
```

### 2. Configure Environment

Edit `.env` with your Stripe credentials:

```bash
# Database Configuration
DATABASE_URL=postgresql://pailey_user:pailey_password@localhost:5432/pailey_db

# Stripe Configuration (get from Stripe Dashboard)
STRIPE_API_KEY=sk_test_your_stripe_secret_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here

# API Configuration
API_BASE_URL=http://localhost:8000
SECRET_KEY=your-secret-key-for-jwt-or-other-auth

# Environment
ENVIRONMENT=development
DEBUG=true
```

### 3. Start the Stack

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- FastAPI backend on port 8000
- React frontend on port 3000

### 4. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **React Dashboard**: http://localhost:3000
- **API Base URL**: http://localhost:8000

## API Usage

### Authentication

All API endpoints require proper configuration. In production, implement proper authentication.

### Core Endpoints

#### Create Payment
```bash
curl -X POST "http://localhost:8000/v1/pay" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: unique-key-123" \
  -d '{
    "agent_id": "agent_001",
    "amount_cents": 1000,
    "currency": "usd",
    "purpose": "Test payment"
  }'
```

#### Get Balance
```bash
curl "http://localhost:8000/v1/balance?agent_id=agent_001&currency=usd"
```

#### Create Payout
```bash
curl -X POST "http://localhost:8000/v1/payout" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent_001",
    "amount_cents": 500,
    "currency": "usd"
  }'
```

#### Get Transactions
```bash
curl "http://localhost:8000/v1/transactions?agent_id=agent_001&limit=10"
```

### Webhook Endpoints

#### Stripe Webhook
```bash
curl -X POST "http://localhost:8000/v1/webhook/stripe" \
  -H "stripe-signature: whsec_..." \
  -H "Content-Type: application/json" \
  -d '{"type": "checkout.session.completed", ...}'
```

## Testing with Stripe

### Test Cards

Use these test card numbers in Stripe Checkout:

- **Success**: `4242 4242 4242 4242`
- **Decline**: `4000 0000 0000 0002`
- **Insufficient Funds**: `4000 0000 0000 9995`

Use any future expiry date and any 3-digit CVC.

### Webhook Testing

1. Install Stripe CLI: https://stripe.com/docs/stripe-cli
2. Login: `stripe login`
3. Forward webhooks: `stripe listen --forward-to localhost:8000/v1/webhook/stripe`
4. Copy the webhook secret to your `.env` file

## Demo Agent

Run the included demo agent to test the API:

```bash
cd demo_agent
python agent.py --agent-id agent_001
```

The demo will:
1. Check initial balance
2. Create a test payment
3. Open Stripe Checkout URL
4. Wait for payment completion
5. Check updated balance
6. Create a test payout
7. Show transaction history

## Development

### Local Development Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   cd frontend && npm install
   ```

2. **Start Database**
   ```bash
   docker-compose up postgres -d
   ```

3. **Run Migrations**
   ```bash
   cd backend
   alembic upgrade head
   ```

4. **Start Backend**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

5. **Start Frontend**
   ```bash
   cd frontend
   npm start
   ```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Format code
black backend/
isort backend/

# Lint code
flake8 backend/
```

## Database Schema

### Core Tables

- **accounts**: Agent and platform accounts
- **transactions**: All money movements
- **entries**: Double-entry bookkeeping entries
- **idempotency_keys**: Idempotency tracking
- **webhook_events**: Webhook event tracking

### Key Relationships

- Each transaction has multiple entries (debit/credit)
- Entries reference accounts and transactions
- Idempotency keys map to transactions
- Webhook events track external provider events

## Security Features

- **Input Validation**: All inputs validated with Pydantic
- **Idempotency**: Prevents duplicate operations
- **Webhook Verification**: HMAC signature verification
- **Rate Limiting**: Basic rate limiting middleware
- **Structured Logging**: Request/response logging with IDs

## Production Considerations

### Security
- Implement proper authentication (JWT, OAuth, etc.)
- Use HTTPS in production
- Implement rate limiting
- Add request validation middleware
- Use environment-specific secrets

### Monitoring
- Add application monitoring (Prometheus, Grafana)
- Implement health checks
- Add metrics collection
- Set up alerting

### Scaling
- Use connection pooling for database
- Implement caching (Redis)
- Add load balancing
- Consider microservices architecture

### Compliance
- Implement audit logging
- Add data retention policies
- Ensure PCI compliance for payment data
- Implement proper backup strategies

## API Documentation

Full API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues:
1. Check the API documentation
2. Review the test cases
3. Check the logs
4. Open an issue on GitHub

## Roadmap

- [ ] Real payout integration (Stripe Connect)
- [ ] Multi-currency support
- [ ] Advanced reconciliation
- [ ] Audit trail improvements
- [ ] Performance optimizations
- [ ] Additional payment providers
- [ ] Mobile app
- [ ] Advanced analytics
