#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${POSTGRES_HOST:-}" ]]; then
  echo "POSTGRES_HOST must be set"
  exit 1
fi

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_FILE="nawia_backup_${TIMESTAMP}.dump"

PGPASSWORD="${POSTGRES_PASSWORD}" pg_dump \
  --host "${POSTGRES_HOST}" \
  --port "${POSTGRES_PORT:-5432}" \
  --username "${POSTGRES_USER}" \
  --dbname "${POSTGRES_DB}" \
  --format custom \
  --file "${OUT_FILE}"

echo "Backup created: ${OUT_FILE}"
