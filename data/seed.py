from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database import ensure_db, seed_database


if __name__ == "__main__":
    ensure_db()
    seed_database()
    print("Database seeded successfully.")
