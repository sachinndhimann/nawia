import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app


def main() -> None:
    target = Path("openapi.json")
    target.write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
    print(f"OpenAPI exported to {target}")


if __name__ == "__main__":
    main()
