# Observability Guide

## Local

```bash
make up
make observability-up
```

Endpoints:

- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (`admin/admin`)
- API metrics: `http://localhost:8000/metrics`

## Metrics emitted

- `http_requests_total{route,method,status}`
- `http_request_duration_seconds_bucket`
- `http_request_errors_total{route,method,status}`
- `rescue_cases_created_total`
- `events_created_total`
- `adoptions_created_total`

## ECS CloudWatch

CloudWatch log group is created by Terraform module and used by ECS task `awslogs` driver.

Suggested alarms:

- 5xx surge on ALB target group
- ECS task restarts
- RDS CPU/storage thresholds
- WAF blocked request anomalies
