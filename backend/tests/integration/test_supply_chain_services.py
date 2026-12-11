from uuid import uuid4

import pytest
from app.core.database import SessionLocal
from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.schemas.inventory import InventoryCreate
from app.schemas.product import ProductCreate
from app.schemas.supplier import SupplierCreate
from app.schemas.warehouse import WarehouseCreate
from app.services.inventory_service import InventoryService
from app.services.product_service import ProductService
from app.services.supplier_service import SupplierService
from app.services.warehouse_service import WarehouseService
from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def cleanup_inventory_setup(db, product_id, warehouse_id):
    """Delete test inventory before deleting its referenced records."""
    db.rollback()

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
            Inventory.product_id == product_id,
            Inventory.warehouse_id == warehouse_id,
        )
    )

    db.execute(
        delete(Product).where(Product.id == product_id)
    )

    db.execute(
        delete(Warehouse).where(Warehouse.id == warehouse_id)
    )

    db.commit()


def test_duplicate_product_sku_rejected(db):
    product = ProductService.create_product(
        db,
        ProductCreate(sku=f"TEST-DUP-{uuid4().hex[:10]}", name="Test Product"),
    )

    try:
        with pytest.raises(HTTPException) as error:
            ProductService.create_product(
                db,
                ProductCreate(sku=product.sku, name="Duplicate"),
            )

        assert error.value.status_code == 409
    finally:
        db.delete(product)
        db.commit()


def test_missing_product_rejected_for_inventory(db):
    with pytest.raises(HTTPException) as error:
        InventoryService.create_inventory(
            db,
            InventoryCreate(
                product_id=999999999,
                warehouse_id=999999999,
                quantity_on_hand=10,
            ),
        )

    assert error.value.status_code == 404


def test_duplicate_inventory_rejected(db):
    product = ProductService.create_product(
        db,
        ProductCreate(
            sku=f"TEST-INV-{uuid4().hex[:10]}",
            name="Inventory Test",
        ),
    )

    warehouse = WarehouseService.create_warehouse(
        db,
        WarehouseCreate(
            code=f"TEST-WH-{uuid4().hex[:10]}",
            name="Inventory Warehouse",
        ),
    )

    try:
        data = InventoryCreate(
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity_on_hand=100,
            reserved_quantity=10,
        )

        InventoryService.create_inventory(db, data)

        with pytest.raises(HTTPException) as error:
            InventoryService.create_inventory(db, data)

        assert error.value.status_code == 409

    finally:
        cleanup_inventory_setup(db, product.id, warehouse.id)


def test_duplicate_supplier_code_rejected(db):
    supplier = SupplierService.create_supplier(
        db,
        SupplierCreate(
            code=f"TEST-SUP-{uuid4().hex[:10]}",
            name="Test Supplier",
        ),
    )

    try:
        with pytest.raises(HTTPException) as error:
            SupplierService.create_supplier(
                db,
                SupplierCreate(code=supplier.code, name="Duplicate"),
            )

        assert error.value.status_code == 409
    finally:
        db.delete(supplier)
        db.commit()


def test_deactivating_product_preserves_inventory(db):
    product = ProductService.create_product(
        db,
        ProductCreate(
            sku=f"TEST-SOFT-P-{uuid4().hex[:10]}",
            name="Soft Delete Product",
        ),
    )

    warehouse = WarehouseService.create_warehouse(
        db,
        WarehouseCreate(
            code=f"TEST-SOFT-W-{uuid4().hex[:10]}",
            name="Soft Delete Warehouse",
        ),
    )

    try:
        inventory = InventoryService.create_inventory(
            db,
            InventoryCreate(
                product_id=product.id,
                warehouse_id=warehouse.id,
                quantity_on_hand=150,
                reserved_quantity=20,
            ),
        )

        inventory_id = inventory.id
        product_id = product.id

        ProductService.delete_product(db, product_id)

        db.expire_all()

        saved_product = db.get(Product, product_id)
        saved_inventory = db.get(Inventory, inventory_id)

        assert saved_product is not None
        assert saved_product.is_active is False

        assert saved_inventory is not None
        assert saved_inventory.quantity_on_hand == 150
        assert saved_inventory.reserved_quantity == 20

    finally:
        cleanup_inventory_setup(db, product.id, warehouse.id)


def test_deactivating_warehouse_preserves_inventory(db):
    product = ProductService.create_product(
        db,
        ProductCreate(
            sku=f"TEST-SOFT-P-{uuid4().hex[:10]}",
            name="Warehouse Test Product",
        ),
    )

    warehouse = WarehouseService.create_warehouse(
        db,
        WarehouseCreate(
            code=f"TEST-SOFT-W-{uuid4().hex[:10]}",
            name="Warehouse Soft Delete Test",
        ),
    )

    try:
        inventory = InventoryService.create_inventory(
            db,
            InventoryCreate(
                product_id=product.id,
                warehouse_id=warehouse.id,
                quantity_on_hand=200,
            ),
        )

        inventory_id = inventory.id
        warehouse_id = warehouse.id

        WarehouseService.delete_warehouse(db, warehouse_id)

        db.expire_all()

        saved_warehouse = db.get(Warehouse, warehouse_id)
        saved_inventory = db.get(Inventory, inventory_id)

        assert saved_warehouse is not None
        assert saved_warehouse.is_active is False

        assert saved_inventory is not None
        assert saved_inventory.quantity_on_hand == 200

    finally:
        cleanup_inventory_setup(db, product.id, warehouse.id)


def test_database_restricts_physical_product_deletion(db):
    product = ProductService.create_product(
        db,
        ProductCreate(
            sku=f"TEST-FK-P-{uuid4().hex[:10]}",
            name="Foreign Key Test Product",
        ),
    )

    warehouse = WarehouseService.create_warehouse(
        db,
        WarehouseCreate(
            code=f"TEST-FK-W-{uuid4().hex[:10]}",
            name="Foreign Key Test Warehouse",
        ),
    )

    try:
        inventory = InventoryService.create_inventory(
            db,
            InventoryCreate(
                product_id=product.id,
                warehouse_id=warehouse.id,
                quantity_on_hand=50,
            ),
        )

        product_id = product.id
        inventory_id = inventory.id

        db.delete(product)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

        assert db.get(Product, product_id) is not None
        assert db.get(Inventory, inventory_id) is not None

    finally:
        cleanup_inventory_setup(db, product.id, warehouse.id)


def test_database_restricts_physical_warehouse_deletion(db):
    product = ProductService.create_product(
        db,
        ProductCreate(
            sku=f"TEST-FK-P-{uuid4().hex[:10]}",
            name="Foreign Key Test Product",
        ),
    )

    warehouse = WarehouseService.create_warehouse(
        db,
        WarehouseCreate(
            code=f"TEST-FK-W-{uuid4().hex[:10]}",
            name="Foreign Key Test Warehouse",
        ),
    )

    try:
        inventory = InventoryService.create_inventory(
            db,
            InventoryCreate(
                product_id=product.id,
                warehouse_id=warehouse.id,
                quantity_on_hand=75,
            ),
        )

        warehouse_id = warehouse.id
        inventory_id = inventory.id

        db.delete(warehouse)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

        assert db.get(Warehouse, warehouse_id) is not None
        assert db.get(Inventory, inventory_id) is not None

    finally:
        cleanup_inventory_setup(db, product.id, warehouse.id)

