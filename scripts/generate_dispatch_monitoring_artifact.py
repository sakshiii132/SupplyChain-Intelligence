import json
from pathlib import Path
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
)


ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw" / "olist"
MODEL_DIR = (
    ROOT / "notebooks" / "supplier_risk"
    / "models" / "supplier_risk"
)
OUTPUT_DIR = ROOT / "data" / "processed" / "supplier_delay"

MODEL_PATH = MODEL_DIR / "random_forest_dispatch_delay.joblib"
METADATA_PATH = MODEL_DIR / "random_forest_dispatch_delay_metadata.json"

OUTPUT_PATH = OUTPUT_DIR / "dispatch_test_predictions.csv"
OUTPUT_METADATA_PATH = OUTPUT_DIR / "dispatch_monitoring_metadata.json"

SPLIT_DATE = pd.Timestamp("2018-05-23 08:16:41.200000")
VALIDATION_CUTOFF = pd.Timestamp("2018-03-17 19:48:19")


def require_files():
    required = [
        RAW_DIR / "olist_orders_dataset.csv",
        RAW_DIR / "olist_order_items_dataset.csv",
        RAW_DIR / "olist_sellers_dataset.csv",
        MODEL_PATH,
        METADATA_PATH,
    ]

    missing = [str(path) for path in required if not path.exists()]

    if missing:
        raise FileNotFoundError(
            "Required files are missing:\n" + "\n".join(missing)
        )


def load_original_data():
    print("Loading original Olist datasets...")

    orders = pd.read_csv(RAW_DIR / "olist_orders_dataset.csv")
    order_items = pd.read_csv(
        RAW_DIR / "olist_order_items_dataset.csv"
    )
    sellers = pd.read_csv(RAW_DIR / "olist_sellers_dataset.csv")

    datetime_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    for column in datetime_columns:
        orders[column] = pd.to_datetime(
            orders[column],
            errors="coerce",
        )

    order_items["shipping_limit_date"] = pd.to_datetime(
        order_items["shipping_limit_date"],
        errors="coerce",
    )

    seller_order_data = (
        order_items
        .groupby(["order_id", "seller_id"], as_index=False)
        .agg(
            total_items=("order_item_id", "count"),
            total_order_value=("price", "sum"),
            total_freight_value=("freight_value", "sum"),
            shipping_limit_date=("shipping_limit_date", "min"),
            average_item_price=("price", "mean"),
        )
    )

    seller_delivery_data = seller_order_data.merge(
        orders,
        on="order_id",
        how="inner",
        validate="many_to_one",
    )

    seller_delivery_data = seller_delivery_data.merge(
        sellers,
        on="seller_id",
        how="left",
        validate="many_to_one",
    )

    delivered_data = seller_delivery_data[
        seller_delivery_data["order_status"].eq("delivered")
    ].copy()

    dispatch_data = delivered_data.dropna(
        subset=["order_delivered_carrier_date"]
    ).copy()

    dispatch_data["dispatch_delay_days"] = (
        dispatch_data["order_delivered_carrier_date"]
        - dispatch_data["shipping_limit_date"]
    ).dt.total_seconds() / (24 * 60 * 60)

    dispatch_data["is_dispatch_late"] = (
        dispatch_data["dispatch_delay_days"] > 0
    ).astype(int)

    dispatch_data["deadline_gap_days"] = (
        dispatch_data["shipping_limit_date"]
        - dispatch_data["order_purchase_timestamp"]
    ).dt.total_seconds() / (24 * 60 * 60)

    clean_dispatch_data = dispatch_data[
        dispatch_data["deadline_gap_days"].between(0, 30)
    ].copy()

    chronology_valid_data = clean_dispatch_data[
        clean_dispatch_data["order_approved_at"].notna()
        & (
            clean_dispatch_data["order_delivered_carrier_date"]
            >= clean_dispatch_data["order_purchase_timestamp"]
        )
        & (
            clean_dispatch_data["order_delivered_carrier_date"]
            >= clean_dispatch_data["order_approved_at"]
        )
    ].copy()

    print("Raw orders:", len(orders))
    print("Seller-order records:", len(seller_order_data))
    print("Chronology-valid records:", len(chronology_valid_data))

    return chronology_valid_data


def create_historical_features(chronology_valid_data):
    print("\nReconstructing leakage-safe seller history...")

    history_source = (
        chronology_valid_data.copy().reset_index(drop=True)
    )

    history_source["prediction_time"] = (
        history_source["order_purchase_timestamp"]
    )

    history_source["dispatch_event_time"] = (
        history_source["order_delivered_carrier_date"]
    )

    n = len(history_source)

    historical_order_count = np.zeros(n, dtype=int)
    historical_late_count = np.zeros(n, dtype=int)
    historical_delay_sum = np.zeros(n, dtype=float)
    prior_global_rate = np.full(n, 0.5, dtype=float)

    global_events = (
        history_source
        .groupby("dispatch_event_time")
        .agg(
            event_count=("is_dispatch_late", "count"),
            late_count=("is_dispatch_late", "sum"),
        )
        .sort_index()
    )

    global_times = global_events.index.to_numpy(
        dtype="datetime64[ns]"
    )

    global_cumulative_orders = (
        global_events["event_count"].cumsum().to_numpy()
    )
    global_cumulative_late = (
        global_events["late_count"].cumsum().to_numpy()
    )

    prediction_times = history_source[
        "prediction_time"
    ].to_numpy(dtype="datetime64[ns]")

    global_positions = np.searchsorted(
        global_times,
        prediction_times,
        side="left",
    ) - 1

    valid_global = global_positions >= 0

    prior_global_rate[valid_global] = (
        global_cumulative_late[global_positions[valid_global]]
        / global_cumulative_orders[global_positions[valid_global]]
    )

    for _, seller_indices in history_source.groupby(
        "seller_id"
    ).groups.items():

        indices = np.asarray(list(seller_indices))

        seller = history_source.loc[indices].copy()

        seller_events = (
            seller
            .groupby("dispatch_event_time")
            .agg(
                event_count=("is_dispatch_late", "count"),
                late_count=("is_dispatch_late", "sum"),
                delay_sum=("dispatch_delay_days", "sum"),
            )
            .sort_index()
        )

        event_times = seller_events.index.to_numpy(
            dtype="datetime64[ns]"
        )

        cumulative_orders = (
            seller_events["event_count"].cumsum().to_numpy()
        )
        cumulative_late = (
            seller_events["late_count"].cumsum().to_numpy()
        )
        cumulative_delay = (
            seller_events["delay_sum"].cumsum().to_numpy()
        )

        query_times = seller[
            "prediction_time"
        ].to_numpy(dtype="datetime64[ns]")

        positions = np.searchsorted(
            event_times,
            query_times,
            side="left",
        ) - 1

        valid = positions >= 0

        historical_order_count[indices[valid]] = (
            cumulative_orders[positions[valid]]
        )
        historical_late_count[indices[valid]] = (
            cumulative_late[positions[valid]]
        )
        historical_delay_sum[indices[valid]] = (
            cumulative_delay[positions[valid]]
        )

    history_source["historical_order_count"] = (
        historical_order_count
    )
    history_source["historical_late_count"] = (
        historical_late_count
    )

    history_source["historical_late_rate"] = (
        historical_late_count + 10 * prior_global_rate
    ) / (
        historical_order_count + 10
    )

    history_source["historical_average_delay"] = (
        historical_delay_sum
        / np.where(
            historical_order_count > 0,
            historical_order_count,
            np.nan,
        )
    )

    seller_history_features = history_source[
        [
            "seller_id",
            "order_id",
            "prediction_time",
            "historical_order_count",
            "historical_late_count",
            "historical_late_rate",
            "historical_average_delay",
        ]
    ].copy()

    if len(seller_history_features) != len(chronology_valid_data):
        raise ValueError("Historical feature row count mismatch.")

    return seller_history_features


def reconstruct_test_dataset(chronology_valid_data, features):
    print("\nReconstructing original model features...")

    model_data = chronology_valid_data.copy()

    model_data["target"] = (
        model_data["is_dispatch_late"].astype(int)
    )

    model_data["purchase_weekday"] = (
        model_data["order_purchase_timestamp"].dt.dayofweek
    )

    model_data["purchase_month"] = (
        model_data["order_purchase_timestamp"].dt.month
    )

    model_data["purchase_hour"] = (
        model_data["order_purchase_timestamp"].dt.hour
    )

    model_data["deadline_gap_days"] = (
        model_data["shipping_limit_date"]
        - model_data["order_purchase_timestamp"]
    ).dt.total_seconds() / (24 * 60 * 60)

    seller_history_features = create_historical_features(
        chronology_valid_data
    )

    model_data = model_data.merge(
        seller_history_features,
        left_on=[
            "seller_id",
            "order_id",
            "order_purchase_timestamp",
        ],
        right_on=[
            "seller_id",
            "order_id",
            "prediction_time",
        ],
        how="left",
        validate="one_to_one",
    )

    model_data = model_data.drop(columns=["prediction_time"])

    if len(model_data) != 96227:
        raise ValueError(
            "Reconstructed dataset row count differs from the "
            f"training notebook. Expected 96227, got {len(model_data)}."
        )

    missing_features = set(features) - set(model_data.columns)

    if missing_features:
        raise ValueError(
            f"Reconstructed features are missing: {sorted(missing_features)}"
        )

    model_data = model_data.sort_values(
        "order_purchase_timestamp"
    ).copy()

    X = model_data[features].copy()
    y = model_data["target"].copy()

    timestamps = model_data["order_purchase_timestamp"]

    fit_mask = timestamps < VALIDATION_CUTOFF

    validation_mask = (
        (timestamps >= VALIDATION_CUTOFF)
        & (timestamps < SPLIT_DATE)
    )

    test_mask = timestamps >= SPLIT_DATE

    if not (fit_mask | validation_mask | test_mask).all():
        raise ValueError("Some records fall outside the original time splits.")

    X_test = X.loc[test_mask].copy()
    y_test = y.loc[test_mask].copy()
    test_rows = model_data.loc[test_mask].copy()

    print("Total reconstructed records:", len(model_data))
    print("Fit records:", int(fit_mask.sum()))
    print("Validation records:", int(validation_mask.sum()))
    print("Test records:", len(X_test))
    print("Test period start:", timestamps.loc[test_mask].min())
    print("Test period end:", timestamps.loc[test_mask].max())

    return X_test, y_test, test_rows


def main():
    require_files()

    with METADATA_PATH.open(encoding="utf-8") as file:
        metadata = json.load(file)

    print("Loading saved Random Forest model...")
    model = joblib.load(MODEL_PATH)

    features = metadata["features"]
    threshold = float(metadata["classification_threshold"])

    if list(model.feature_names_in_) != features:
        raise ValueError("Saved model feature order differs from metadata.")

    chronology_valid_data = load_original_data()

    X_test, y_test, test_rows = reconstruct_test_dataset(
        chronology_valid_data,
        features,
    )

    if len(X_test) != metadata["test_samples"]:
        raise ValueError(
            f"Test sample mismatch: expected {metadata['test_samples']}, "
            f"got {len(X_test)}."
        )

    print("\nGenerating predictions with the saved model...")

    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= threshold).astype(int)
    actual = y_test.to_numpy(dtype=int)

    metrics = {
        "Accuracy": accuracy_score(actual, predictions),
        "Balanced Accuracy": balanced_accuracy_score(actual, predictions),
        "Precision": precision_score(actual, predictions, zero_division=0),
        "Recall": recall_score(actual, predictions, zero_division=0),
        "F1 Score": f1_score(actual, predictions, zero_division=0),
        "ROC-AUC": roc_auc_score(actual, probabilities),
        "PR-AUC": average_precision_score(actual, probabilities),
    }

    expected_metrics = metadata["test_metrics"]

    print("\n=== SAVED METRICS VS REPRODUCED METRICS ===")

    maximum_difference = 0.0

    for name, reproduced in metrics.items():
        expected = float(expected_metrics[name])
        difference = abs(expected - float(reproduced))
        maximum_difference = max(maximum_difference, difference)

        print(
            f"{name:20s} saved={expected:.6f} "
            f"reproduced={reproduced:.6f} "
            f"difference={difference:.8f}"
        )

    print("\nMaximum metric difference:", maximum_difference)

    if maximum_difference > 0.0001:
        raise ValueError(
            "Reproduced test metrics do not sufficiently match the "
            "saved training metadata. No monitoring artifact was saved."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    predictions_data = pd.DataFrame({
        "order_purchase_timestamp": (
            test_rows["order_purchase_timestamp"].to_numpy()
        ),
        "actual_dispatch_late": actual,
        "predicted_dispatch_late": predictions,
        "late_probability": probabilities,
        "classification_threshold": threshold,
    })

    predictions_data.to_csv(OUTPUT_PATH, index=False)

    output_metadata = {
        "model_name": metadata["model_name"],
        "evaluation_source": "Reproduced untouched chronological test set",
        "training_dataset": metadata["training_dataset"],
        "test_samples": len(predictions_data),
        "classification_threshold": threshold,
        "split_date": str(SPLIT_DATE),
        "validation_cutoff": str(VALIDATION_CUTOFF),
        "metrics": {
            key: float(value)
            for key, value in metrics.items()
        },
        "maximum_metric_difference": maximum_difference,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "note": (
            "Historical offline evaluation baseline. This is not "
            "live production monitoring."
        ),
    }

    with OUTPUT_METADATA_PATH.open("w", encoding="utf-8") as file:
        json.dump(output_metadata, file, indent=4)

    print("\nMONITORING ARTIFACTS SAVED")
    print(OUTPUT_PATH)
    print(OUTPUT_METADATA_PATH)
    print("\nDISPATCH TEST PREDICTION RECONSTRUCTION PASSED")


if __name__ == "__main__":
    main()
