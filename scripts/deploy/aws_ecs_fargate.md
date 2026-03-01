# AWS ECS Fargate Deployment (Scalable)

## Architecture

- ECR: API image
- ECS Fargate: FastAPI service
- ALB: public ingress
- RDS Postgres: managed DB
- CloudWatch Logs: centralized logs
- Secrets Manager: `DATABASE_URL`, `ADMIN_TOKEN`, `API_KEY_PEPPER`
- WAFv2: ALB protection + rate limiting

## Terraform

Use `infra/terraform/envs/dev` and `infra/terraform/envs/prod`.

```bash
cd infra/terraform/envs/dev
terraform init
terraform plan -var-file=terraform.tfvars
terraform apply -var-file=terraform.tfvars
```

## ECS deployment flow

1. Build and push image to ECR.
2. Update ECS task definition image tag.
3. Force new deployment.

Manual commands:

```bash
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker build -t nawia:dev .
docker tag nawia:dev <account>.dkr.ecr.<region>.amazonaws.com/nawia:dev
docker push <account>.dkr.ecr.<region>.amazonaws.com/nawia:dev

aws ecs update-service \
  --cluster nawia-dev-cluster \
  --service nawia-dev-service \
  --force-new-deployment
```

## Secrets Manager wiring

Store these keys in a single secret JSON or separate secrets:

- `DATABASE_URL`
- `ADMIN_TOKEN`
- `API_KEY_PEPPER`

ECS task definition `secrets` section references ARNs.

## Rollout and rollback

- Rolling deploy is handled by ECS minimum healthy percent.
- Rollback: redeploy previous image tag in task definition and force deployment.
- Runbook details in `scripts/deploy/runbooks.md`.
