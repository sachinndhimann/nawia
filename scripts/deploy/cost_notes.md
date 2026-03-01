# Cost Notes (Rough Monthly Estimates)

## Lightsail (starter, cheapest)

- 1GB RAM / 1 vCPU instance: about $7 to $10
- Snapshot backups, transfer, and domain add-ons: small extra
- Total starter range: about $10 to $20/month

## ECS + RDS (scalable baseline)

- ECS Fargate (small always-on task): about $15 to $40
- ALB: about $16 to $25
- RDS Postgres (db.t4g.micro/small + storage): about $20 to $60
- CloudWatch logs + data transfer + WAF: about $10 to $35+
- Total baseline: about $60 to $160+/month

## Scaling path recommendation

1. Start on Lightsail while validating product/ops.
2. Move to ECS+RDS when tenant load, uptime, and isolation requirements grow.
3. Add CloudFront dashboard and WAF early for safer public traffic.
