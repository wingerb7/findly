# Findly AI Search - Development Makefile

.PHONY: help install test test-cov lint format clean docker-build docker-run docker-stop load-test

# Default target
help:
	@echo "Findly AI Search - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  install     - Install dependencies"
	@echo "  test        - Run tests"
	@echo "  test-cov    - Run tests with coverage"
	@echo "  test-smoke  - Run smoke tests only"
	@echo "  lint        - Run linting checks"
	@echo "  format      - Format code"
	@echo "  clean       - Clean up generated files"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build - Build Docker image"
	@echo "  docker-run   - Run with Docker Compose"
	@echo "  docker-stop  - Stop Docker services"
	@echo ""
	@echo "Load Testing:"
	@echo "  load-test   - Run load tests with Locust"
	@echo ""
	@echo "Database:"
	@echo "  db-setup    - Setup database"
	@echo "  db-reset    - Reset database"
	@echo ""

# Development commands
install:
	@echo "Installing dependencies..."
	pip install -r ai_shopify_search/requirements_minimal.txt
	pip install -r ai_shopify_search/requirements_dev.txt

test:
	@echo "Running tests..."
	cd ai_shopify_search && pytest tests/ -v

test-cov:
	@echo "Running tests with coverage..."
	cd ai_shopify_search && pytest tests/ -v --cov=ai_shopify_search --cov-report=html --cov-report=term-missing

lint:
	@echo "Running linting checks..."
	cd ai_shopify_search && flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	cd ai_shopify_search && flake8 . --count --exit-zero --max-complexity=10 --max-line-length=88 --statistics
	cd ai_shopify_search && mypy . --ignore-missing-imports

format:
	@echo "Formatting code..."
	cd ai_shopify_search && black .
	cd ai_shopify_search && isort .

clean:
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf ai_shopify_search/reports/
	rm -rf ai_shopify_search/htmlcov/
	rm -rf ai_shopify_search/.pytest_cache/
	rm -rf ai_shopify_search/.mypy_cache/

# Docker commands
docker-build:
	@echo "Building Docker image..."
	docker build -t findly-ai-search .

docker-run:
	@echo "Starting services with Docker Compose..."
	docker-compose up -d

docker-stop:
	@echo "Stopping Docker services..."
	docker-compose down

# Load testing
load-test:
	@echo "Running load tests..."
	cd load_test && locust -f locustfile.py --host=http://localhost:8000

load-test-headless:
	@echo "Running headless load tests..."
	cd load_test && locust -f locustfile.py --host=http://localhost:8000 --users=50 --spawn-rate=5 --run-time=5m --headless

# Database commands
db-setup:
	@echo "Setting up database..."
	@echo "Make sure PostgreSQL is running and accessible"
	createdb findly || echo "Database 'findly' already exists"

db-reset:
	@echo "Resetting database..."
	dropdb findly --if-exists
	createdb findly

# Security checks
security:
	@echo "Running security scan..."
	cd ai_shopify_search && bandit -r . -f json -o security-report.json

# Performance testing
perf-test:
	@echo "Running performance tests..."
	cd ai_shopify_search && python -m pytest tests/performance/ -v

# Development server
dev-server:
	@echo "Starting development server..."
	cd ai_shopify_search && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production server
prod-server:
	@echo "Starting production server..."
	cd ai_shopify_search && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Health check
health:
	@echo "Checking service health..."
	curl -f http://localhost:8000/health || echo "Service is not healthy"

# Setup development environment
setup-dev:
	@echo "Setting up development environment..."
	make install
	make db-setup
	mkdir -p ai_shopify_search/logs
	mkdir -p ai_shopify_search/data/databases
	mkdir -p ai_shopify_search/reports
	@echo "Development environment setup complete!"

# CI/CD simulation
ci-simulate:
	@echo "Simulating CI/CD pipeline..."
	make lint
	make test-cov
	make security
	make load-test-headless
	@echo "CI/CD simulation complete!"

# Full development workflow
dev-workflow:
	@echo "Running full development workflow..."
	make format
	make lint
	make test-cov
	make security
	@echo "Development workflow complete!" 

# Demo Store Image Generation
check-stores:
	@echo "Checking demo store sizes..."
	python check_store_sizes.py

demo-images-store:
	@echo "Generating demo images for smallest store..."
	python generate_demo_images_for_store.py \
		--database-name "findly_interieur_haven" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--batch-size 5

demo-images-store-dry-run:
	@echo "Dry run: Showing what would be generated for demo store..."
	python generate_demo_images_for_store.py \
		--database-name "findly_interieur_haven" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--dry-run \
		--verbose

demo-images-store-custom:
	@echo "Generating demo images for custom store..."
	python generate_demo_images_for_store.py \
		--database-name "$$STORE_NAME" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--batch-size 5

# Demo Image Generation
demo-images:
	@echo "Generating demo images for interieur-haven store..."
	python generate_demo_images.py \
		--store-id "interieur-haven" \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--batch-size 10

demo-images-dry-run:
	@echo "Dry run: Showing what would be generated..."
	python generate_demo_images.py \
		--store-id "interieur-haven" \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--dry-run \
		--verbose

demo-images-test:
	@echo "Testing demo image generation..."
	python generate_demo_images.py \
		--store-id "test-store" \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--openai-api-key "$$OPENAI_API_KEY" \
		--dry-run \
		--verbose

# Test AI Image Prompts
test-ai-prompts:
	@echo "Testing AI Image Prompt Generator..."
	python test_ai_image_prompts.py

# Rich Product Model Tests
test-rich-model:
	@echo "Testing Rich Product Model..."
	python test_rich_product_model.py

# Upgrade existing stores
upgrade-stores:
	@echo "Upgrading all stores to rich product model..."
	python upgrade_store_to_rich_model.py \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--verbose

upgrade-store:
	@echo "Upgrading specific store to rich product model..."
	python upgrade_store_to_rich_model.py \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--store-id "interieur-haven" \
		--verbose

upgrade-stores-dry-run:
	@echo "Dry run: Showing what would be upgraded..."
	python upgrade_store_to_rich_model.py \
		--database-url "postgresql://findly_user:findly_pass@localhost:5432/findly_db" \
		--dry-run \
		--verbose

# Database migrations
migrate:
	@echo "Running database migrations..."
	cd ai_shopify_search && alembic upgrade head

migrate-rollback:
	@echo "Rolling back last migration..."
	cd ai_shopify_search && alembic downgrade -1

# Development server
dev:
	@echo "Starting development server..."
	uvicorn ai_shopify_search.main:app --reload --host 0.0.0.0 --port 8000

# Testing
test:
	@echo "Running all tests..."
	pytest tests/ -v --cov=ai_shopify_search --cov-report=html

test-unit:
	@echo "Running unit tests..."
	pytest tests/unit/ -v

test-smoke:
	@echo "Running smoke tests..."
	pytest tests/smoke/ -q

test-integration:
	@echo "Running integration tests..."
	pytest tests/integration/ -v

# Code quality
lint:
	@echo "Running linter..."
	cd ai_shopify_search && flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	cd ai_shopify_search && flake8 . --count --exit-zero --max-complexity=10 --max-line-length=88 --statistics
	cd ai_shopify_search && pylint -j 2 ai_shopify_search || true

format:
	@echo "Formatting code..."
	black ai_shopify_search/ tests/ --line-length=88

type-check:
	@echo "Running type checker..."
	mypy ai_shopify_search/ --ignore-missing-imports

lint-pylint:
	@echo "Running pylint (non-blocking)..."
	pylint -j 2 ai_shopify_search || true

lint-flake8:
	@echo "Running flake8..."
	cd ai_shopify_search && flake8 .

# Embeddings backfill
reembed:
	@echo "Re-embedding products..."
	PYTHONPATH="$(PWD):$(PWD)/..:$$PYTHONPATH" python3 scripts/reembed_products.py $(ARGS)

# Clean up
clean:
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage

# Help
help:
	@echo "Available commands:"
	@echo "  demo-images          - Generate AI images for demo store"
	@echo "  demo-images-dry-run  - Show what would be generated (dry run)"
	@echo "  demo-images-test     - Test demo image generation"
	@echo "  test-ai-prompts      - Test AI Image Prompt Generator"
	@echo "  test-rich-model      - Test Rich Product Model"
	@echo "  upgrade-stores       - Upgrade all stores to rich model"
	@echo "  upgrade-store        - Upgrade specific store"
	@echo "  upgrade-stores-dry-run - Show what would be upgraded (dry run)"
	@echo "  migrate              - Run database migrations"
	@echo "  migrate-rollback     - Rollback last migration"
	@echo "  dev                  - Start development server"
	@echo "  test                 - Run all tests"
	@echo "  test-unit            - Run unit tests"
	@echo "  test-integration     - Run integration tests"
	@echo "  lint                 - Run linter"
	@echo "  format               - Format code"
	@echo "  type-check           - Run type checker"
	@echo "  clean                - Clean up cache files"
	@echo "  reembed              - Re-embed products (use ARGS='--store-id demo --batch-size 100')"
	@echo "  help                 - Show this help message" 