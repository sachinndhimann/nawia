# CI/CD Overview

## Workflows

- `ci.yml`: lint, test, docker build
- `security.yml`: dependency scan and container scan
- `deploy-dev.yml`: auto deploy on `main`
- `deploy-prod.yml`: manual workflow dispatch (with environment approval)

## OIDC (no static AWS keys)

GitHub Actions assumes AWS IAM roles through OIDC trust policy.

Required repository secrets:

- `AWS_REGION`
- `AWS_ACCOUNT_ID`
- `DEV_DEPLOY_ROLE_ARN`
- `PROD_DEPLOY_ROLE_ARN`

## Deployment pattern

1. Build and push image to ECR.
2. Run Terraform apply for target env.
3. Update ECS service to new task definition/image.
