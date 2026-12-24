import argparse
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import select

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal  # noqa: E402
from app.models.supplier import Supplier  # noqa: E402

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "olist"
ORDERS_FILE = DATA_DIR / "olist_orders_dataset.csv"
ITEMS_FILE = DATA_DIR / "olist_order_items_dataset.csv"

TWO_DECIMALS = Decimal("0.01")


def decimal_value(value) -> Decimal:
    return Decimal(str(value)).quantize(
        TWO_DECIMALS,
        rounding=ROUND_HALF_UP,
    )


def calculate_historical_metrics() -> pd.DataFrame:
    required_files = [ORDERS_FILE, ITEMS_FILE]

    for file_path in required_files:
        if not file_path.is_file():
            raise FileNotFoundError(f"Required dataset not found: {file_path}")

    orders = pd.read_csv(
        ORDERS_FILE,
        usecols=[
            "order_id",
            "order_status",
            "order_approved_at",
            "order_delivered_carrier_date",
        ],
        dtype={"order_id": str},
    )

    items = pd.read_csv(
        ITEMS_FILE,
        usecols=[
            "order_id",
            "order_item_id",
            "seller_id",
            "shipping_limit_date",
        ],
        dtype={
            "order_id": str,
            "seller_id": str,
        },
    )

    for column in [
        "order_approved_at",
        "order_delivered_carrier_date",
    ]:
        orders[column] = pd.to_datetime(
            orders[column],
            errors="coerce",
        )

    items["shipping_limit_date"] = pd.to_datetime(
        items["shipping_limit_date"],
        errors="coerce",
    )

    # Count each seller-order combination once.
    seller_orders = (
        items.groupby(
            ["seller_id", "order_id"],
            as_index=False,
        )
        .agg(
            shipping_deadline=("shipping_limit_date", "min"),
        )
    )

    data = seller_orders.merge(
        orders,
        on="order_id",
        how="inner",
        validate="many_to_one",
    )

    valid = data.loc[
        (data["order_status"] == "delivered")
        & data["order_approved_at"].notna()
        & data["order_delivered_carrier_date"].notna()
        & data["shipping_deadline"].notna()
    ].copy()

    valid["lead_time_days"] = (
        valid["order_delivered_carrier_date"]
        - valid["order_approved_at"]
    ).dt.total_seconds() / 86400

    valid = valid.loc[
        valid["lead_time_days"] >= 0
    ].copy()

    valid["on_time"] = (
        valid["order_delivered_carrier_date"]
        <= valid["shipping_deadline"]
    )

    metrics = (
        valid.groupby("seller_id")
        .agg(
            completed_dispatches=("order_id", "nunique"),
            on_time_dispatches=("on_time", "sum"),
            average_lead_time=("lead_time_days", "mean"),
        )
        .reset_index()
    )

    metrics["reliability_score"] = (
        metrics["on_time_dispatches"]
        / metrics["completed_dispatches"]
        * 100
    )

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import historical Olist supplier performance metrics."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Persist calculated metrics in PostgreSQL.",
    )
    args = parser.parse_args()

    print("\nCalculating historical supplier metrics...")

    metrics = calculate_historical_metrics()

    metrics_by_seller = {
        row.seller_id: {
            "reliability_score": decimal_value(row.reliability_score),
            "lead_time_days": decimal_value(row.average_lead_time),
            "completed_dispatches": int(row.completed_dispatches),
        }
        for row in metrics.itertuples(index=False)
    }

    total_dispatches = int(metrics["completed_dispatches"].sum())

    print("\n--- Historical analysis ---")
    print("Eligible seller-order dispatches:", total_dispatches)
    print("Suppliers with eligible history:", len(metrics))

    with SessionLocal() as db:
        suppliers = db.scalars(
            select(Supplier).order_by(Supplier.id)
        ).all()

        suppliers_by_code = {
            supplier.code: supplier
            for supplier in suppliers
        }

        matched = {
            code: metric
            for code, metric in metrics_by_seller.items()
            if code in suppliers_by_code
        }

        unmatched = len(metrics_by_seller) - len(matched)
        without_history = len(suppliers) - len(matched)

        if len(suppliers_by_code) != len(suppliers):
            raise RuntimeError("Duplicate supplier codes detected.")

        if not matched:
            raise RuntimeError("No historical suppliers matched the database.")

        reliability_values = [
            float(metric["reliability_score"])
            for metric in matched.values()
        ]

        lead_time_values = [
            float(metric["lead_time_days"])
            for metric in matched.values()
        ]

        print("\n--- Database matching ---")
        print("Total suppliers in database:", len(suppliers))
        print("Matched suppliers:", len(matched))
        print("Historical sellers without database matches:", unmatched)
        print("Suppliers without eligible history:", without_history)
        print("Average supplier reliability:",
              f"{sum(reliability_values) / len(reliability_values):.2f}%")
        print("Average supplier dispatch lead time:",
              f"{sum(lead_time_values) / len(lead_time_values):.2f} days")

        print("\nSample calculated metrics:")
        for code in list(matched)[:10]:
            metric = matched[code]
            print(
                f"{code} | "
                f"Reliability: {metric['reliability_score']}% | "
                f"Lead time: {metric['lead_time_days']} days | "
                f"Dispatches: {metric['completed_dispatches']}"
            )

        if not args.apply:
            print("\nDRY RUN: No database records were changed.")
            print("Review the results, then rerun with --apply to import.")
            return

        try:
            updated = 0

            for code, metric in matched.items():
                supplier = suppliers_by_code[code]

                supplier.reliability_score = metric["reliability_score"]
                supplier.lead_time_days = metric["lead_time_days"]

                updated += 1

            db.commit()

            print("\n--- Import completed successfully ---")
            print("Updated suppliers:", updated)
            print("Suppliers without eligible history:", without_history)
            print("Eligible dispatch records:", total_dispatches)

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    main()
