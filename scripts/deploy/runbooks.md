# Runbooks

## Incident checklist

1. Confirm scope: single endpoint, single tenant, or global.
2. Check `/healthz`, ALB target health, ECS desired/running count.
3. Inspect CloudWatch logs for spike window.
4. Check RDS connectivity, storage, and CPU.
5. Verify Secrets Manager values and recent rotations.
6. Check WAF blocked/requested patterns.
7. Communicate incident status and ETA.

## Deploy rollback

1. Identify last healthy image tag.
2. Update ECS task definition to previous tag.
3. `aws ecs update-service --force-new-deployment`.
4. Verify health checks and public endpoint smoke checks.

## DB restore (Lightsail)

1. Put service in maintenance mode or scale down writers.
2. Run `./scripts/restore_db.sh <dump_file>` with env vars set.
3. Re-run smoke tests.
4. Resume traffic.

## Secret rotation

1. Rotate `ADMIN_TOKEN` and `API_KEY_PEPPER` in Secrets Manager.
2. Recompute/reissue org API keys when pepper changes.
3. Force ECS new deployment.
4. Validate auth on private endpoints.
