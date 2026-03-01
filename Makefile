SHELL := /bin/bash

PROJECT_NAME := nawia
COMPOSE := docker compose
OBS_COMPOSE := docker compose -f docker-compose.observability.yml

.PHONY: up down logs migrate seed demo smoke fmt lint test openapi observability-up observability-down

up:
	$(COMPOSE) up -d --build db api nginx dashboard

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f api

wait-db:
	@echo "Waiting for Postgres..."
	@until $(COMPOSE) exec -T db pg_isready -U nawia -d nawia >/dev/null 2>&1; do sleep 2; done
	@echo "Postgres is ready"

migrate:
	$(COMPOSE) run --rm api alembic upgrade head

seed:
	$(COMPOSE) run --rm api python -m app.services.seed

openapi:
	$(COMPOSE) run --rm api python scripts/export_openapi.py

smoke:
	$(COMPOSE) run --rm api python scripts/smoke.py

fmt:
	ruff format .
	ruff check . --fix

lint:
	ruff format . --check
	ruff check .

test:
	pytest

observability-up:
	$(OBS_COMPOSE) up -d

observability-down:
	$(OBS_COMPOSE) down

demo:
	$(MAKE) up
	$(MAKE) wait-db
	$(MAKE) migrate
	$(MAKE) seed
	@FROM_DATE=$$(date -u -d "30 days ago" +%F); \
	TO_DATE=$$(date -u +%F); \
	echo ""; \
	echo "NAWIA Demo is ready:"; \
	echo "- FastAPI docs: http://localhost:8000/docs"; \
	echo "- Public overview: http://localhost:8000/v1/public/cities/Dharamshala/overview?from=$$FROM_DATE&to=$$TO_DATE"; \
	echo "- Public zones: http://localhost:8000/v1/public/cities/Dharamshala/zones?from=$$FROM_DATE&to=$$TO_DATE"; \
	echo "- Public daily zone (replace zone_id): http://localhost:8000/v1/public/zones/<ZONE_ID>/daily?from=$$FROM_DATE&to=$$TO_DATE"; \
	echo "- Streamlit dashboard: http://localhost:8501"; \
	echo "- Grafana (if you run make observability-up): http://localhost:3000 (admin/admin)"; \
	echo ""; \
	echo "Sample curl:"; \
	echo "curl \"http://localhost:8000/v1/public/cities/Dharamshala/overview?from=$$FROM_DATE&to=$$TO_DATE\""
