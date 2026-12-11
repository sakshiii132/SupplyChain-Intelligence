from datetime import date

from app.repositories.supplier_delivery_repository import (
    SupplierDeliveryRepository,
)
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.supplier_delivery import (
    SupplierDeliveryCreate,
    SupplierDeliveryUpdate,
)
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class SupplierDeliveryService:

    @staticmethod
    def _validate_delivery_state(
        expected_delivery_date: date,
        actual_delivery_date: date | None,
        order_date: date,
        quantity_ordered: int,
        quantity_received: int,
        delivery_status: str,
    ) -> None:
        if expected_delivery_date < order_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Expected delivery date cannot precede order date.",
            )

        if quantity_received < 0 or quantity_received > quantity_ordered:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Received quantity must be between zero and ordered quantity.",
            )

        if actual_delivery_date is not None and actual_delivery_date < order_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Actual delivery date cannot precede order date.",
            )

        if delivery_status == "pending":
            valid = quantity_received == 0 and actual_delivery_date is None
        elif delivery_status == "partially_received":
            valid = (
                0 < quantity_received < quantity_ordered
                and actual_delivery_date is None
            )
        elif delivery_status == "delivered":
            valid = (
                quantity_received == quantity_ordered
                and actual_delivery_date is not None
            )
        elif delivery_status == "cancelled":
            valid = actual_delivery_date is None
        else:
            valid = False

        if not valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Delivery status, received quantity and actual date are inconsistent.",
            )

    @staticmethod
    def create_delivery(
        db: Session,
        supplier_id: int,
        delivery_data: SupplierDeliveryCreate,
    ):
        supplier = SupplierRepository.get_by_id(db, supplier_id)

        if supplier is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Supplier not found.",
            )

        try:
            delivery = SupplierDeliveryRepository.create(
                db,
                supplier_id,
                delivery_data.model_dump(),
            )
            db.commit()
            db.refresh(delivery)
            return delivery
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Delivery record violates a database constraint.",
            ) from exc

    @staticmethod
    def get_delivery(
        db: Session,
        supplier_id: int,
        delivery_id: int,
    ):
        delivery = SupplierDeliveryRepository.get_by_id(db, delivery_id)

        if delivery is None or delivery.supplier_id != supplier_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Supplier delivery not found.",
            )

        return delivery

    @staticmethod
    def get_deliveries(
        db: Session,
        supplier_id: int,
        skip: int = 0,
        limit: int = 50,
        delivery_status: str | None = None,
    ):
        if SupplierRepository.get_by_id(db, supplier_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Supplier not found.",
            )

        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid pagination parameters.",
            )

        allowed_statuses = {
            "pending",
            "partially_received",
            "delivered",
            "cancelled",
        }

        if delivery_status is not None and delivery_status not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid delivery status filter.",
            )

        return SupplierDeliveryRepository.get_by_supplier(
            db,
            supplier_id,
            skip,
            limit,
            delivery_status,
        )

    @staticmethod
    def update_delivery(
        db: Session,
        supplier_id: int,
        delivery_id: int,
        delivery_data: SupplierDeliveryUpdate,
    ):
        delivery = SupplierDeliveryService.get_delivery(
            db,
            supplier_id,
            delivery_id,
        )

        update_data = delivery_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Provide at least one field to update.",
            )

        new_state = {
            "expected_delivery_date": delivery.expected_delivery_date,
            "actual_delivery_date": delivery.actual_delivery_date,
            "order_date": delivery.order_date,
            "quantity_ordered": delivery.quantity_ordered,
            "quantity_received": delivery.quantity_received,
            "status": delivery.status,
        }
        new_state.update(update_data)

        SupplierDeliveryService._validate_delivery_state(
            expected_delivery_date=new_state["expected_delivery_date"],
            actual_delivery_date=new_state["actual_delivery_date"],
            order_date=new_state["order_date"],
            quantity_ordered=new_state["quantity_ordered"],
            quantity_received=new_state["quantity_received"],
            delivery_status=new_state["status"],
        )

        try:
            updated = SupplierDeliveryRepository.update(
                db,
                delivery,
                update_data,
            )
            db.commit()
            db.refresh(updated)
            return updated
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Delivery update violates a database constraint.",
            ) from exc

    @staticmethod
    def calculate_delivery_performance(delivery):
        if delivery.status != "delivered" or delivery.actual_delivery_date is None:
            return {
                "delay_days": None,
                "delivered_on_time": None,
            }

        delay_days = (
            delivery.actual_delivery_date - delivery.expected_delivery_date
        ).days

        return {
            "delay_days": delay_days,
            "delivered_on_time": delay_days <= 0,
        }

    @staticmethod
    def calculate_supplier_performance(deliveries: list) -> dict:
        total_orders = len(deliveries)

        completed = [
            delivery for delivery in deliveries
            if delivery.status == "delivered"
        ]

        pending = [
            delivery for delivery in deliveries
            if delivery.status == "pending"
        ]

        partially_received = [
            delivery for delivery in deliveries
            if delivery.status == "partially_received"
        ]

        cancelled = [
            delivery for delivery in deliveries
            if delivery.status == "cancelled"
        ]

        performance = [
            SupplierDeliveryService.calculate_delivery_performance(delivery)
            for delivery in completed
        ]

        on_time_count = sum(
            1 for item in performance
            if item["delivered_on_time"] is True
        )

        late_count = sum(
            1 for item in performance
            if item["delivered_on_time"] is False
        )

        delays = [
            max(item["delay_days"], 0)
            for item in performance
            if item["delay_days"] is not None
        ]

        eligible_orders = [
            delivery for delivery in deliveries
            if delivery.status != "cancelled"
        ]

        total_ordered_quantity = sum(
            delivery.quantity_ordered
            for delivery in eligible_orders
        )

        total_received_quantity = sum(
            delivery.quantity_received
            for delivery in eligible_orders
        )

        on_time_rate = (
            round(on_time_count / len(completed) * 100, 2)
            if completed else None
        )

        average_delay = (
            round(sum(delays) / len(delays), 2)
            if delays else None
        )

        fulfilment_rate = (
            round(
                total_received_quantity / total_ordered_quantity * 100,
                2,
            )
            if total_ordered_quantity else None
        )

        return {
            "total_orders": total_orders,
            "completed_orders": len(completed),
            "pending_orders": len(pending),
            "partially_received_orders": len(partially_received),
            "cancelled_orders": len(cancelled),
            "on_time_deliveries": on_time_count,
            "late_deliveries": late_count,
            "on_time_delivery_rate": on_time_rate,
            "average_delay_days": average_delay,
            "total_ordered_quantity": total_ordered_quantity,
            "total_received_quantity": total_received_quantity,
            "quantity_fulfilment_rate": fulfilment_rate,
        }

    @staticmethod
    def get_supplier_performance(db: Session, supplier_id: int) -> dict:
        supplier = SupplierRepository.get_by_id(db, supplier_id)

        if supplier is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Supplier not found.",
            )

        deliveries = SupplierDeliveryRepository.get_all_by_supplier(
            db,
            supplier_id,
        )

        return SupplierDeliveryService.calculate_supplier_performance(
            deliveries
        )
