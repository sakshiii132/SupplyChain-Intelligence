from uuid import uuid4

from app.core.database import SessionLocal
from app.main import app
from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from fastapi.testclient import TestClient
from sqlalchemy import delete, select

client = TestClient(app)


def create_test_product_and_warehouse():
    suffix = uuid4().hex[:10]

    product_response = client.post(
        "/api/v1/products/",
        json={
            "sku": f"INV-PROD-{suffix}",
            "name": "Inventory API Test Product",
        },
    )
    assert product_response.status_code == 201, product_response.text

    warehouse_response = client.post(
        "/api/v1/warehouses/",
        json={
            "code": f"INV-WH-{suffix}",
            "name": "Inventory API Test Warehouse",
        },
    )
    assert warehouse_response.status_code == 201, warehouse_response.text

    return product_response.json(), warehouse_response.json()


def cleanup_inventory_setup(product_id, warehouse_id):
    """Remove test ledger entries before removing their inventory record."""
    db = SessionLocal()

    try:
        inventory_ids = db.scalars(
            select(Inventory.id).where(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
        ).all()

        if inventory_ids:
            db.execute(
                delete(InventoryMovement).where(
                    InventoryMovement.inventory_id.in_(inventory_ids)
                )
            )

            db.execute(
                delete(Inventory).where(
                    Inventory.id.in_(inventory_ids)
                )
            )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def cleanup_test_parents(product_id, warehouse_id):
    client.delete(f"/api/v1/warehouses/{warehouse_id}")
    client.delete(f"/api/v1/products/{product_id}")


def test_inventory_create_read_update_and_delete():
    product, warehouse = create_test_product_and_warehouse()
    inventory_id = None

    try:
        create_response = client.post(
            "/api/v1/inventory/",
            json={
                "product_id": product["id"],
                "warehouse_id": warehouse["id"],
                "quantity_on_hand": 100,
                "reserved_quantity": 20,
                "unit_cost": "25.50",
                "reorder_point": 30,
            },
        )

        assert create_response.status_code == 201, create_response.text

        inventory = create_response.json()
        inventory_id = inventory["id"]

        assert inventory["quantity_on_hand"] == 100
        assert inventory["reserved_quantity"] == 20

        history_response = client.get(
            f"/api/v1/inventory/{inventory_id}/movements"
        )

        assert history_response.status_code == 200
        history = history_response.json()

        assert len(history) == 1
        assert history[0]["movement_type"] == "opening_balance"
        assert history[0]["quantity_before"] == 0
        assert history[0]["quantity_after"] == 100
        assert history[0]["reserved_after"] == 20

        read_response = client.get(
            f"/api/v1/inventory/{inventory_id}"
        )

        assert read_response.status_code == 200

        update_response = client.patch(
            f"/api/v1/inventory/{inventory_id}",
            json={
                "unit_cost": "30.50",
                "reorder_point": 40,
            },
        )

        assert update_response.status_code == 200
        assert update_response.json()["quantity_on_hand"] == 100
        assert update_response.json()["unit_cost"] == "30.50"
        assert update_response.json()["reorder_point"] == 40

        invalid_stock_update = client.patch(
            f"/api/v1/inventory/{inventory_id}",
            json={"quantity_on_hand": 120},
        )

        assert invalid_stock_update.status_code == 422

        stock_in_response = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/stock-in",
            json={
                "quantity": 10,
                "reference_number": "TEST-STOCK-IN",
            },
        )

        assert stock_in_response.status_code == 201, stock_in_response.text
        assert stock_in_response.json()["quantity_after"] == 110

        stock_out_response = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/stock-out",
            json={
                "quantity": 30,
                "reference_number": "TEST-STOCK-OUT",
            },
        )

        assert stock_out_response.status_code == 201, stock_out_response.text
        assert stock_out_response.json()["quantity_after"] == 80

        final_inventory = client.get(
            f"/api/v1/inventory/{inventory_id}"
        ).json()

        assert final_inventory["quantity_on_hand"] == 80
        assert final_inventory["reserved_quantity"] == 20

        warehouse_response = client.get(
            f"/api/v1/inventory/warehouse/{warehouse['id']}"
        )

        assert warehouse_response.status_code == 200
        assert len(warehouse_response.json()) == 1

        delete_response = client.delete(
            f"/api/v1/inventory/{inventory_id}"
        )

        assert delete_response.status_code == 409

    finally:
        cleanup_inventory_setup(product["id"], warehouse["id"])
        cleanup_test_parents(product["id"], warehouse["id"])


def test_duplicate_inventory_rejected():
    product, warehouse = create_test_product_and_warehouse()

    try:
        data = {
            "product_id": product["id"],
            "warehouse_id": warehouse["id"],
            "quantity_on_hand": 50,
            "reserved_quantity": 10,
        }

        first_response = client.post(
            "/api/v1/inventory/",
            json=data,
        )

        assert first_response.status_code == 201, first_response.text

        duplicate_response = client.post(
            "/api/v1/inventory/",
            json=data,
        )

        assert duplicate_response.status_code == 409

    finally:
        cleanup_inventory_setup(product["id"], warehouse["id"])
        cleanup_test_parents(product["id"], warehouse["id"])


def test_reserved_quantity_cannot_exceed_stock():
    product, warehouse = create_test_product_and_warehouse()

    try:
        response = client.post(
            "/api/v1/inventory/",
            json={
                "product_id": product["id"],
                "warehouse_id": warehouse["id"],
                "quantity_on_hand": 10,
                "reserved_quantity": 5,
            },
        )

        assert response.status_code == 201, response.text
        inventory_id = response.json()["id"]

        invalid_stock_update = client.patch(
            f"/api/v1/inventory/{inventory_id}",
            json={"quantity_on_hand": 3},
        )

        assert invalid_stock_update.status_code == 422

        invalid_stock_out = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/stock-out",
            json={"quantity": 6},
        )

        assert invalid_stock_out.status_code == 422

        unchanged_inventory = client.get(
            f"/api/v1/inventory/{inventory_id}"
        ).json()

        assert unchanged_inventory["quantity_on_hand"] == 10
        assert unchanged_inventory["reserved_quantity"] == 5

    finally:
        cleanup_inventory_setup(product["id"], warehouse["id"])
        cleanup_test_parents(product["id"], warehouse["id"])


def test_inventory_not_found():
    response = client.get("/api/v1/inventory/999999999")
    assert response.status_code == 404


def test_inventory_list():
    response = client.get("/api/v1/inventory/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_adjustments_reserve_and_release():
    product, warehouse = create_test_product_and_warehouse()

    try:
        create_response = client.post(
            "/api/v1/inventory/",
            json={
                "product_id": product["id"],
                "warehouse_id": warehouse["id"],
                "quantity_on_hand": 100,
                "reserved_quantity": 20,
            },
        )

        assert create_response.status_code == 201, create_response.text
        inventory_id = create_response.json()["id"]

        adjustment_in = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/adjustment-in",
            json={"quantity": 15},
        )
        assert adjustment_in.status_code == 201, adjustment_in.text
        assert adjustment_in.json()["quantity_after"] == 115

        adjustment_out = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/adjustment-out",
            json={"quantity": 10},
        )
        assert adjustment_out.status_code == 201, adjustment_out.text
        assert adjustment_out.json()["quantity_after"] == 105

        reserve = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/reserve",
            json={"quantity": 25},
        )
        assert reserve.status_code == 201, reserve.text
        assert reserve.json()["reserved_after"] == 45

        release = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/release",
            json={"quantity": 15},
        )
        assert release.status_code == 201, release.text
        assert release.json()["reserved_after"] == 30

        invalid_reserve = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/reserve",
            json={"quantity": 100},
        )
        assert invalid_reserve.status_code == 422

        invalid_release = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/release",
            json={"quantity": 50},
        )
        assert invalid_release.status_code == 422

        invalid_adjustment_out = client.post(
            f"/api/v1/inventory/{inventory_id}/movements/adjustment-out",
            json={"quantity": 100},
        )
        assert invalid_adjustment_out.status_code == 422

        final_inventory = client.get(
            f"/api/v1/inventory/{inventory_id}"
        ).json()

        assert final_inventory["quantity_on_hand"] == 105
        assert final_inventory["reserved_quantity"] == 30

        history = client.get(
            f"/api/v1/inventory/{inventory_id}/movements"
        )

        assert history.status_code == 200
        movement_types = {
            movement["movement_type"] for movement in history.json()
        }

        assert {
            "opening_balance",
            "adjustment_in",
            "adjustment_out",
            "reserve",
            "release",
        }.issubset(movement_types)

    finally:
        cleanup_inventory_setup(product["id"], warehouse["id"])
        cleanup_test_parents(product["id"], warehouse["id"])

def test_inventory_movement_history_filters_and_pagination():
    product, warehouse = create_test_product_and_warehouse()

    try:
        inventory_response = client.post(
            "/api/v1/inventory/",
            json={
                "product_id": product["id"],
                "warehouse_id": warehouse["id"],
                "quantity_on_hand": 100,
                "reserved_quantity": 0,
            },
        )
        assert inventory_response.status_code == 201, inventory_response.text

        inventory_id = inventory_response.json()["id"]
        base_url = f"/api/v1/inventory/{inventory_id}/movements"

        opening_history = client.get(base_url)
        assert opening_history.status_code == 200
        opening = opening_history.json()[0]

        stock_in_response = client.post(
            f"{base_url}/stock-in",
            json={"quantity": 20},
        )
        assert stock_in_response.status_code == 201, stock_in_response.text
        stock_in = stock_in_response.json()

        reserve_response = client.post(
            f"{base_url}/reserve",
            json={"quantity": 10},
        )
        assert reserve_response.status_code == 201, reserve_response.text
        reserve = reserve_response.json()

        # Filter by movement type.
        stock_in_filter = client.get(
            base_url,
            params={"movement_type": "stock_in"},
        )
        assert stock_in_filter.status_code == 200
        assert len(stock_in_filter.json()) == 1
        assert stock_in_filter.json()[0]["id"] == stock_in["id"]

        opening_filter = client.get(
            base_url,
            params={"movement_type": "opening_balance"},
        )
        assert opening_filter.status_code == 200
        assert len(opening_filter.json()) == 1
        assert opening_filter.json()[0]["id"] == opening["id"]

        # Verify inclusive date filtering.
        date_filter = client.get(
            base_url,
            params={
                "start_date": opening["created_at"],
                "end_date": stock_in["created_at"],
            },
        )
        assert date_filter.status_code == 200

        date_filter_ids = {
            movement["id"] for movement in date_filter.json()
        }
        assert opening["id"] in date_filter_ids
        assert stock_in["id"] in date_filter_ids
        assert reserve["id"] not in date_filter_ids

        # Verify pagination and newest-first ordering.
        first_page = client.get(
            base_url,
            params={"skip": 0, "limit": 1},
        )
        second_page = client.get(
            base_url,
            params={"skip": 1, "limit": 1},
        )

        assert first_page.status_code == 200
        assert second_page.status_code == 200
        assert len(first_page.json()) == 1
        assert len(second_page.json()) == 1
        assert first_page.json()[0]["id"] == reserve["id"]
        assert second_page.json()[0]["id"] != reserve["id"]

        # Invalid movement type must be rejected.
        invalid_type = client.get(
            base_url,
            params={"movement_type": "unknown_movement"},
        )
        assert invalid_type.status_code == 422

        # Reversed date range must be rejected.
        invalid_range = client.get(
            base_url,
            params={
                "start_date": reserve["created_at"],
                "end_date": opening["created_at"],
            },
        )
        assert invalid_range.status_code == 422

        # Timezone-naive timestamps must be rejected.
        naive_date = client.get(
            base_url,
            params={"start_date": "2026-12-01T00:00:00"},
        )
        assert naive_date.status_code == 422

    finally:
        cleanup_inventory_setup(product["id"], warehouse["id"])
        cleanup_test_parents(product["id"], warehouse["id"])
