# API Gateway + WAF Options

## Option A (Recommended): ALB + WAF

- Lower complexity for containerized FastAPI on ECS.
- WAFv2 WebACL associated directly with ALB.
- Supports managed rule groups and rate-based rules.

## Option B: API Gateway in front of ALB (Optional)

- Useful for API keys, plans, stage-level controls.
- Added latency/cost and more complexity.
- Module included at `infra/terraform/modules/apigateway`.

## WAF Baseline Rules

- AWSManagedRulesCommonRuleSet
- AWSManagedRulesKnownBadInputsRuleSet
- Rate-based rule (example: 2000 req / 5 min / IP)

Terraform `waf` module outputs WebACL ARN. Associate to ALB in env config.
