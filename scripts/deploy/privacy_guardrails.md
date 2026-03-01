# Privacy Guardrails

## Public API prohibited fields

Never expose in public endpoints:

- Exact latitude/longitude of incidents
- Private case notes (`notes_private`)
- Media URLs (`case_media.url`)
- Adopter identity/contact details (no PII)
- Internal metadata that can identify rescuers/reporters

## Public API allowed data

- Aggregated counts by city and zone
- Daily trends at zone granularity
- No per-case records

## Zone privacy policy

- `privacy_level=high`: use aggregated outputs only, no micro-location fields.
- `privacy_level=standard`: same as above for v0.1 (future versions may allow coarser maps only).

## Redaction rules

- Strip private notes and media references from all public serializers.
- Use zone-level aggregation windows (daily or larger).
- Apply minimum threshold policy for low-volume zones in later versions.
