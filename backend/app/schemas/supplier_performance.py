from pydantic import BaseModel, ConfigDict


class SupplierPerformanceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_orders: int
    completed_orders: int
    pending_orders: int
    partially_received_orders: int
    cancelled_orders: int

    on_time_deliveries: int
    late_deliveries: int

    on_time_delivery_rate: float | None
    average_delay_days: float | None

    total_ordered_quantity: int
    total_received_quantity: int
    quantity_fulfilment_rate: float | None
