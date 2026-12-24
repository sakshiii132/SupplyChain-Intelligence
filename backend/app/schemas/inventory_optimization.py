from pydantic import BaseModel, ConfigDict, Field


class InventoryOptimizationSummary(BaseModel):
    products_simulated: int = Field(ge=0)
    total_demand: int = Field(ge=0)
    fulfilled_demand: int = Field(ge=0)
    lost_sales: int = Field(ge=0)
    service_level_percentage: float = Field(ge=0, le=100)
    products_with_stockouts: int = Field(ge=0)
    total_stockout_days: int = Field(ge=0)
    total_replenishment_orders: int = Field(ge=0)


class InventoryRecommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: str
    abc_category: str
    avg_daily_demand: float = Field(ge=0)
    safety_stock: float = Field(ge=0)
    recommended_reorder_point: int = Field(ge=0)
    initial_inventory: int = Field(ge=0)
    service_level: float = Field(ge=0, le=100)
    lost_sales: int = Field(ge=0)
    stockout_days: int = Field(ge=0)
    replenishment_orders: int = Field(ge=0)
    inventory_action: str


class InventoryRecommendationList(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1, le=500)
    offset: int = Field(ge=0)
    recommendations: list[InventoryRecommendation]


class InventorySensitivityResult(BaseModel):
    lead_time_days: int = Field(gt=0)
    average_safety_stock: float = Field(ge=0)
    average_reorder_point: float = Field(ge=0)
    products_with_reorder_point_above_5: int = Field(ge=0)


class InventorySensitivityResponse(BaseModel):
    scenarios: list[InventorySensitivityResult]
    data_source: str
    note: str
