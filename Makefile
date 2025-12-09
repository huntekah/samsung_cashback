# Makefile for Samsung Cashback Promo Monitor (uv-based, modern style)

.PHONY: run run_ui lint lint_fix test test_cov install clean docker docker-build

# Local development
run:
	uv run python app_runner.py

run_ui:
	uv run python app_runner.py --ui

# Linting and formatting
lint:
	uv run ruff check --fix-only src
	uv run ruff check --select I --fix src
	uv run ruff format src

lint_fix:
	uv run ruff check --fix --unsafe-fixes --fixable ALL src

# Testing
test:
	uv run pytest --color=yes

test_cov:
	uv run pytest --color=yes --cov=src --cov-report=term-missing

# Install dependencies
install:
	uv pip install -r requirements.txt

# Clean up
clean:
	rm -rf __pycache__ .pytest_cache .ruff_cache
	find . -name '*.pyc' -delete

# Docker
# Build docker image with uv and run with compose
docker-build:
	docker build -t samsung-cashback:latest .

docker:
	docker-compose up --build
