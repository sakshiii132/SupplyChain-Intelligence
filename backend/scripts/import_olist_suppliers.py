import csv
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal  # noqa: E402
from app.models.supplier import Supplier  # noqa: E402

CSV_PATH = PROJECT_ROOT / "data" / "raw" / "olist" / "olist_sellers_dataset.csv"


def import_suppliers():
    with CSV_PATH.open("r", encoding="utf-8", newline="") as file:
        sellers = list(csv.DictReader(file))

    if not sellers:
        raise ValueError("Seller CSV is empty.")

    seller_ids = [row["seller_id"].strip() for row in sellers]

    if any(not seller_id for seller_id in seller_ids):
        raise ValueError("CSV contains an empty seller ID.")

    if len(seller_ids) != len(set(seller_ids)):
        raise ValueError("CSV contains duplicate seller IDs.")

    db = SessionLocal()

    try:
        existing_codes = {
            code
            for (code,) in db.query(Supplier.code).all()
        }

        new_suppliers = []

        for row in sellers:
            seller_id = row["seller_id"].strip()

            if seller_id in existing_codes:
                continue

            city = row["seller_city"].strip().title()
            state = row["seller_state"].strip().upper()

            new_suppliers.append(
                Supplier(
                    code=seller_id,
                    name=f"Olist Seller {seller_id} - {city}, {state}",
                    country="Brazil",
                    is_active=True,
                    contact_email=None,
                    contact_phone=None,
                    lead_time_days=None,
                    reliability_score=None,
                )
            )

        if new_suppliers:
            db.add_all(new_suppliers)

        db.commit()

        print(f"CSV records validated: {len(sellers)}")
        print(f"Existing suppliers skipped: {len(sellers) - len(new_suppliers)}")
        print(f"New suppliers imported: {len(new_suppliers)}")
        print(f"Total suppliers in database: {db.query(Supplier).count()}")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import_suppliers()
