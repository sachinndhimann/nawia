import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import get_settings
from app.core.security import generate_api_key, hash_api_key
from app.db.crud.orgs import create_org_api_key, get_org
from app.db.session import SessionLocal


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a hashed API key for an org")
    parser.add_argument("--org-id", required=True)
    parser.add_argument("--label", default="manual-key")
    args = parser.parse_args()

    settings = get_settings()
    raw_key = generate_api_key(prefix="nawia")
    key_hash = hash_api_key(raw_key, settings.api_key_pepper)

    with SessionLocal() as db:
        org = get_org(db, args.org_id)
        if not org:
            raise SystemExit(f"Org not found: {args.org_id}")

        key = create_org_api_key(
            db,
            org_id=args.org_id,
            key_hash=key_hash,
            label=args.label,
        )

    print("API key created")
    print(f"key_id={key.id}")
    print(f"org_id={key.org_id}")
    print(f"raw_api_key={raw_key}")


if __name__ == "__main__":
    main()
