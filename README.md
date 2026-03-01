# NAWIA v0.1

National Animal Welfare Intelligence API (MVP): multi-tenant FastAPI service for animal welfare rescue operations with private org ingestion APIs and privacy-safe public aggregated APIs.

## 5-minute quickstart

```bash
make demo
```

`make demo` automatically:

- starts Docker services (db + api + nginx + dashboard)
- waits for Postgres readiness
- applies Alembic migrations
- seeds 30 days of data for Dharamshala (4 zones + Peepal Farm)
- prints FastAPI docs URL, example public URLs, Streamlit URL, Grafana URL hint, and sample `curl`

Then open the URLs printed in your terminal.

## What this repo includes

- FastAPI + SQLAlchemy 2 + Alembic + Postgres
- Multi-tenant private ingestion endpoints (org-auth via `X-API-Key`)
- Admin endpoints (protected by `X-Admin-Token`)
- Public aggregated endpoints with no sensitive fields
- Dockerized local environment with seed data
- Prometheus + Grafana local observability stack
- Terraform IaC (VPC, ECR, ECS, ALB, RDS, IAM OIDC, WAF, optional API Gateway, S3+CloudFront dashboard)
- GitHub Actions CI/CD and security scanning
- Streamlit internal dashboard + static public dashboard
- Postman collection + OpenAPI export script + generated `openapi.json`

## Local commands

```bash
make up
make migrate
make seed
make smoke
make fmt
make lint
make test
make observability-up
make observability-down
make down
```

## Local URLs

- API docs: `http://localhost:8000/docs`
- API health: `http://localhost:8000/healthz`
- Streamlit dashboard: `http://localhost:8501`
- Prometheus: `http://localhost:9090` (after `make observability-up`)
- Grafana: `http://localhost:3000` (admin/admin, after `make observability-up`)

## Seeded org and keys (local)

- Org ID: `org_peepal_farm`
- Seed API key: `peepal-farm-dev-key`
- Admin token in compose: `dev-admin-token`

## Smoke checks

`make smoke` validates:

- `GET /healthz` returns `200`
- `GET /v1/public/cities/Dharamshala/overview` includes required aggregate keys
- `GET /metrics` returns Prometheus metrics content

## API summary

### Private

- `POST /v1/orgs` (admin)
- `POST /v1/orgs/{org_id}/api-keys` (admin)
- `POST /v1/zones` (org-auth or admin)
- `GET /v1/zones` (org-auth or admin)
- `POST /v1/orgs/{org_id}/rescue-cases` (org-auth)
- `GET /v1/orgs/{org_id}/rescue-cases` (org-auth)
- `POST /v1/orgs/{org_id}/events` (org-auth)
- `GET /v1/orgs/{org_id}/events` (org-auth)
- `POST /v1/orgs/{org_id}/adoptions` (org-auth)
- `POST /v1/adoptions/{adoption_id}/followups` (org-auth)

### Public

- `GET /v1/public/cities/{city}/overview?from=YYYY-MM-DD&to=YYYY-MM-DD`
- `GET /v1/public/cities/{city}/zones?from=YYYY-MM-DD&to=YYYY-MM-DD`
- `GET /v1/public/zones/{zone_id}/daily?from=YYYY-MM-DD&to=YYYY-MM-DD`

## Postman and OpenAPI

- Postman collection: `postman/nawia.postman_collection.json`
- Postman environment: `postman/nawia.postman_environment.json`
- Generated OpenAPI file: `openapi.json`
- Regenerate OpenAPI (inside api container):

```bash
docker compose run --rm api python scripts/export_openapi.py
```

## Security controls in v0.1

- API keys stored as hashes only
- Constant-time hash comparison
- Admin token authentication for admin endpoints
- Local Nginx rate limiting
- WAFv2 managed + rate-based rules in AWS module
- Security response headers and CORS config
- Secrets Manager integration in ECS Terraform stack
- Dependency scan (`pip-audit`) and container scan (`trivy`) in CI

## Observability

- Structured JSON logs with `request_id`
- `/metrics` exports:
  - `http_requests_total`
  - `http_request_duration_seconds` histogram
  - `http_request_errors_total`
  - `rescue_cases_created_total`
  - `events_created_total`
  - `adoptions_created_total`

See: `scripts/deploy/observability.md`

## AWS deployment docs

- Lightsail (cheap): `scripts/deploy/aws_lightsail.md`
- ECS Fargate (scalable): `scripts/deploy/aws_ecs_fargate.md`
- API Gateway/WAF options: `scripts/deploy/aws_apigw_waf.md`
- CI/CD runbook: `scripts/deploy/ci_cd.md`
- Operations runbooks: `scripts/deploy/runbooks.md`
- Cost notes: `scripts/deploy/cost_notes.md`
- Privacy guardrails: `scripts/deploy/privacy_guardrails.md`

## Terraform notes

Env stacks:

- `infra/terraform/envs/dev`
- `infra/terraform/envs/prod`

Remote state example (recommended):

1. Create state bucket and lock table.
2. Run `terraform init -backend-config=backend.hcl` using provided `backend.hcl.example`.

Backend files are included in both env directories.

## CI/CD and OIDC

Workflows:

- `.github/workflows/ci.yml`
- `.github/workflows/security.yml`
- `.github/workflows/deploy-dev.yml`
- `.github/workflows/deploy-prod.yml`

GitHub Actions uses AWS OIDC assume-role (no long-lived access keys).

## Backup/Restore

- Backup script: `scripts/backup_db.sh`
- Restore script: `scripts/restore_db.sh`

Use details in `scripts/deploy/aws_lightsail.md` and `scripts/deploy/runbooks.md`.
