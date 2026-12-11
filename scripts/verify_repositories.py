
from decimal import Decimal
from uuid import uuid4

from app.core.database import SessionLocal
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.warehouse import Warehouse
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.supplier_repository import SupplierRepository
from app.repositories.warehouse_repository import WarehouseRepository
from app.schemas.inventory import InventoryCreate, InventoryUpdate
from app.schemas.product import ProductCreate, ProductUpdate
from app.schemas.supplier import SupplierCreate, SupplierUpdate
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate


def verify_repositories():
    db = SessionLocal()
    token = uuid4().hex[:8].upper()

    product_id = None
    warehouse_id = None
    supplier_id = None

    try:
        # 1. PRODUCT
        product = ProductRepository.create(
            db,
            ProductCreate(
                sku=f"TEST-{token}",
                name="Repository Test Product",
            ),
        )
        product_id = product.id

        assert ProductRepository.get_by_id(db, product_id) is not None
        assert ProductRepository.get_by_sku(db, product.sku) is not None

        ProductRepository.update(
            db, product, ProductUpdate(name="Updated Test Product")
        )
        assert product.name == "Updated Test Product"
        print("PRODUCT CRUD: PASSED")

        # 2. WAREHOUSE
        warehouse = WarehouseRepository.create(
            db,
            WarehouseCreate(
                code=f"WH-{token}",
                name="Repository Test Warehouse",
            ),
        )
        warehouse_id = warehouse.id

        assert WarehouseRepository.get_by_id(db, warehouse_id) is not None
        assert WarehouseRepository.get_by_code(db, warehouse.code) is not None

        WarehouseRepository.update(
            db, warehouse, WarehouseUpdate(city="Mumbai")
        )
        assert warehouse.city == "Mumbai"
        print("WAREHOUSE CRUD: PASSED")

        # 3. SUPPLIER
        supplier = SupplierRepository.create(
            db,
            SupplierCreate(
                code=f"SUP-{token}",
                name="Repository Test Supplier",
                lead_time_days=5,
            ),
        )
        supplier_id = supplier.id

        assert SupplierRepository.get_by_id(db, supplier_id) is not None
        assert SupplierRepository.get_by_code(db, supplier.code) is not None

        SupplierRepository.update(
            db, supplier, SupplierUpdate(lead_time_days=7)
        )
        assert supplier.lead_time_days == 7
        print("SUPPLIER CRUD: PASSED")

        # 4. INVENTORY
        inventory = InventoryRepository.create(
            db,
            InventoryCreate(
                product_id=product_id,
                warehouse_id=warehouse_id,
                quantity_on_hand=100,
                reserved_quantity=10,
                reorder_point=20,
                unit_cost=Decimal("12.50"),
            ),
        )

        assert InventoryRepository.get_by_id(db, inventory.id) is not None

        assert (
            InventoryRepository.get_by_product_and_warehouse(
                db, product_id, warehouse_id
            )
            is not None
        )

        assert len(
            InventoryRepository.get_by_warehouse(db, warehouse_id)
        ) >= 1

        InventoryRepository.update(
            db, inventory, InventoryUpdate(reorder_point=30)
        )
        assert inventory.reorder_point == 30
        print("INVENTORY CRUD: PASSED")

        # Delete inventory before its referenced product and warehouse.
        InventoryRepository.delete(db, inventory)
        SupplierRepository.delete(db, supplier)
        WarehouseRepository.delete(db, warehouse)
        ProductRepository.delete(db, product)

        print("\nALL FOUR REPOSITORY DATABASE TESTS PASSED")

    finally:
        db.rollback()

        # Clean up any records left behind if a test fails.
        remaining_inventory = None
        if product_id is not None and warehouse_id is not None:
            remaining_inventory = (
                InventoryRepository.get_by_product_and_warehouse(
                    db, product_id, warehouse_id
                )
            )

        if remaining_inventory is not None:
            InventoryRepository.delete(db, remaining_inventory)

        if supplier_id is not None:
            remaining_supplier = SupplierRepository.get_by_id(db, supplier_id)
            if remaining_supplier is not None:
                SupplierRepository.delete(db, remaining_supplier)

        if warehouse_id is not None:
            remaining_warehouse = WarehouseRepository.get_by_id(
                db, warehouse_id
            )
            if remaining_warehouse is not None:
                WarehouseRepository.delete(db, remaining_warehouse)

        if product_id is not None:
            remaining_product = ProductRepository.get_by_id(db, product_id)
            if remaining_product is not None:
                ProductRepository.delete(db, remaining_product)

        db.close()


if __name__ == "__main__":
    verify_repositories()
