.PHONY: help install dev test run validate clean docker-build docker-up docker-down format lint

# Default target
.DEFAULT_GOAL := help

# Variables
PYTHON := python3
VENV := venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest
BLACK := $(VENV)/bin/black
FLAKE8 := $(VENV)/bin/flake8

help: ## Show this help message
	@echo "LEGO Vision API - Makefile Commands"
	@echo "===================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install production dependencies
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "✓ Dependencies installed"

dev: install ## Install development dependencies
	@echo "✓ Development environment ready"

validate: ## Validate setup (check Ollama, dependencies, etc.)
	$(PYTHON) scripts/validate_setup.py

run: ## Run the API server
	$(PYTHON) -m app.main

run-dev: ## Run the API server with auto-reload
	$(VENV)/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

test: ## Run tests
	$(PYTEST) tests/ -v

test-cov: ## Run tests with coverage
	$(PYTEST) tests/ -v --cov=app --cov-report=html --cov-report=term

test-api: ## Test API endpoints (server must be running)
	./examples/test_api.sh

format: ## Format code with black
	$(BLACK) app/ tests/

lint: ## Lint code with flake8
	$(FLAKE8) app/ tests/ --max-line-length=120

check: format lint test ## Run all checks (format, lint, test)

clean: ## Clean up temporary files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache htmlcov .coverage
	rm -rf *.log
	@echo "✓ Cleaned temporary files"

clean-all: clean ## Clean everything including venv
	rm -rf $(VENV)
	@echo "✓ Cleaned all files"

docker-build: ## Build Docker image
	docker build -t lego-vision-api:latest .

docker-up: ## Start Docker container
	docker-compose up -d

docker-down: ## Stop Docker container
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

setup: ## Initial setup (install + validate + create .env)
	@if [ ! -f .env ]; then cp .env.example .env; echo "✓ Created .env file"; fi
	@$(MAKE) install
	@$(MAKE) validate

deploy-systemd: ## Deploy as systemd service (requires sudo)
	@echo "Installing systemd service..."
	@sudo cp lego-vision-api.service /etc/systemd/system/
	@sudo systemctl daemon-reload
	@sudo systemctl enable lego-vision-api
	@echo "✓ Systemd service installed"
	@echo "Start with: sudo systemctl start lego-vision-api"

logs: ## Tail application logs
	tail -f lego_vision.log

.env: ## Create .env from example
	cp .env.example .env
	@echo "✓ Created .env file - please edit with your settings"
