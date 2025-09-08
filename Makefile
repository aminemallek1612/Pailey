# Pailey Makefile

.PHONY: help setup db dev test smoke stripe_listen recon clean build up down logs

help: ## Show this help message
	@echo "Pailey - Financial API for AI Agents"
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create and populate .env from .env.example if missing
	@if [ ! -f .env ]; then \
		cp env.example .env; \
		echo "✅ Created .env from template"; \
		echo "⚠️  Please edit .env with your Stripe credentials"; \
	else \
		echo "✅ .env already exists"; \
	fi

db: ## Start docker compose and run alembic upgrade head
	docker-compose up -d postgres
	@echo "⏳ Waiting for database to be ready..."
	sleep 10
	cd backend && python -m alembic upgrade head
	@echo "✅ Database migrations completed"

dev: ## Start backend and frontend in watch mode
	@echo "🚀 Starting development environment..."
	docker-compose up -d postgres
	@echo "⏳ Waiting for database..."
	sleep 10
	cd backend && python -m alembic upgrade head
	cd backend && python ../scripts/seed.py
	@echo "✅ Starting backend and frontend..."
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
	cd frontend && npm start &
	@echo "✅ Development environment started"
	@echo "📊 Dashboard: http://localhost:3000"
	@echo "📚 API Docs: http://localhost:8000/docs"

test: ## Run unit and integration tests with coverage
	./scripts/run_tests.sh

smoke: ## Run end-to-end smoke script
	@echo "🧪 Running smoke tests..."
	./scripts/smoke.sh

stripe_listen: ## Run Stripe CLI to forward webhooks to POST /v1/webhook/stripe
	./scripts/stripe_listen.sh

recon: ## Trigger the recon job endpoint in dev
	@echo "🔍 Running reconciliation..."
	curl -s "http://localhost:8000/v1/internal/recon" | jq . || echo "❌ Reconciliation failed"

install: ## Install dependencies
	pip install -r requirements.txt
	cd frontend && npm install

test-backend: ## Run backend tests only
	cd backend && pytest -v

test-frontend: ## Run frontend tests only
	cd frontend && npm test

clean: ## Clean up containers and volumes
	docker-compose down -v
	docker system prune -f

build: ## Build Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs
	docker-compose logs -f

logs-backend: ## Show backend logs
	docker-compose logs -f backend

logs-frontend: ## Show frontend logs
	docker-compose logs -f frontend

migrate: ## Run database migrations
	cd backend && alembic upgrade head

migrate-create: ## Create new migration (usage: make migrate-create MESSAGE="description")
	cd backend && alembic revision --autogenerate -m "$(MESSAGE)"

demo: ## Run demo agent
	cd demo_agent && python agent.py

demo-balance: ## Check agent balance
	cd demo_agent && python agent.py --balance-only

format: ## Format code
	black backend/
	isort backend/
	cd frontend && npm run format

lint: ## Lint code
	flake8 backend/
	cd frontend && npm run lint

reset-db: ## Reset database
	docker-compose down -v
	docker-compose up -d postgres
	sleep 5
	cd backend && alembic upgrade head

health: ## Check service health
	@echo "Checking API health..."
	@curl -s http://localhost:8000/health | jq . || echo "API not responding"
	@echo "Checking frontend..."
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend OK" || echo "Frontend not responding"
