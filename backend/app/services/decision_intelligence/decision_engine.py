from app.ml.optimization.inventory_optimization_predictor import (
    InventoryOptimizationPredictor,
)
from app.ml.prediction.demand_forecasting_predictor import (
    DemandForecastingPredictor,
)
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.supplier_delivery_repository import (
    SupplierDeliveryRepository,
)
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.decision_intelligence.decision import (
    DecisionEvidence,
    DecisionIntelligenceResponse,
    DecisionRecommendation,
)
from app.services.supplier_risk_service import SupplierRiskService
from sqlalchemy.orm import Session


class DecisionEngine:
    """Generate read-only operational decision recommendations."""

    GENERATED_BY = "SupplyChain Intelligence Decision Engine"

    DATA_NOTE = (
        "Supplier and inventory recommendations use live operational "
        "database records. Historical replenishment recommendations use "
        "separate Olist simulation artifacts and are not linked to internal "
        "database product IDs."
    )

    @staticmethod
    def _get_all_records(repository, db: Session) -> list:
        """Retrieve records in batches without relying on a single page."""
        records = []
        offset = 0
        batch_size = 500

        while True:
            batch = repository.get_all(
                db,
                skip=offset,
                limit=batch_size,
            )

            records.extend(batch)

            if len(batch) < batch_size:
                break

            offset += batch_size

        return records

    @staticmethod
    def _supplier_recommendations(db: Session) -> list:
        recommendations = []

        suppliers = DecisionEngine._get_all_records(
            SupplierRepository,
            db,
        )

        for supplier in suppliers:
            if not supplier.is_active:
                continue

            deliveries = SupplierDeliveryRepository.get_all_by_supplier(
                db,
                supplier.id,
            )

            risk = SupplierRiskService.calculate_risk(deliveries)
            score = risk["risk_score"]

            if score is None:
                continue

            if score < 30:
                continue

            priority = "critical" if score >= 60 else "high"

            recommendations.append(
                DecisionRecommendation(
                    decision_id=f"supplier-risk-{supplier.id}",
                    category="supplier_risk",
                    priority=priority,
                    title=f"Review supplier risk: {supplier.name}",
                    explanation=(
                        f"Supplier {supplier.name} has a risk score of "
                        f"{score}/100 ({risk['risk_level']})."
                    ),
                    recommended_action=(
                        "Review supplier delivery performance, investigate "
                        "the recorded risk factors, and evaluate alternative "
                        "sourcing where appropriate."
                    ),
                    evidence=[
                        DecisionEvidence(
                            metric="Supplier risk score",
                            observed_value=score,
                            threshold=60,
                            explanation=(
                                "Rule-based score calculated from delivery "
                                "performance, fulfilment, delays, and "
                                "outstanding orders."
                            ),
                        ),
                        DecisionEvidence(
                            metric="Completed deliveries",
                            observed_value=risk["completed_deliveries"],
                            explanation=risk["message"],
                        ),
                    ],
                    entity_type="supplier",
                    entity_id=supplier.id,
                    data_source="Live supplier delivery records",
                    limitations=[
                        "Supplier risk is rule-based, not an ML prediction.",
                        f"Risk confidence: {risk['confidence']}.",
                    ],
                )
            )

        return recommendations

    @staticmethod
    def _inventory_recommendations(db: Session) -> list:
        recommendations = []

        inventory_records = DecisionEngine._get_all_records(
            InventoryRepository,
            db,
        )

        for inventory in inventory_records:
            if not inventory.product.is_active:
                continue

            if not inventory.warehouse.is_active:
                continue

            available_stock = (
                inventory.quantity_on_hand - inventory.reserved_quantity
            )

            if available_stock > inventory.reorder_point:
                continue

            priority = (
                "critical"
                if available_stock == 0
                else "high"
            )

            product = inventory.product
            warehouse = inventory.warehouse

            recommendations.append(
                DecisionRecommendation(
                    decision_id=f"inventory-risk-{inventory.id}",
                    category="inventory_risk",
                    priority=priority,
                    title=f"Low stock: {product.name}",
                    explanation=(
                        f"{product.name} at {warehouse.name} has "
                        f"{available_stock} available units, compared "
                        f"with a reorder point of {inventory.reorder_point}."
                    ),
                    recommended_action=(
                        "Review replenishment requirements and determine "
                        "whether a purchase or stock transfer is necessary."
                    ),
                    evidence=[
                        DecisionEvidence(
                            metric="Available stock",
                            observed_value=available_stock,
                            threshold=inventory.reorder_point,
                            explanation=(
                                "Available stock equals quantity on hand "
                                "minus reserved quantity."
                            ),
                        ),
                        DecisionEvidence(
                            metric="Reserved quantity",
                            observed_value=inventory.reserved_quantity,
                            explanation="Units already reserved.",
                        ),
                    ],
                    entity_type="inventory",
                    entity_id=inventory.id,
                    data_source="Live PostgreSQL inventory records",
                    limitations=[
                        "Does not include a live supplier lead-time estimate.",
                        "Reorder point is the value configured in the inventory record.",
                    ],
                )
            )

        return recommendations

    @staticmethod
    def _historical_replenishment_recommendations(
        predictor: InventoryOptimizationPredictor,
    ) -> list:
        recommendations = []

        historical_records = predictor.get_recommendations(
            limit=500,
            offset=0,
        )

        for record in historical_records:
            action = str(record["inventory_action"]).strip()

            if not action or action.lower() in {"none", "no_action", "nan"}:
                continue

            recommendations.append(
                DecisionRecommendation(
                    decision_id=(
                        f"historical-replenishment-{record['product_id']}"
                    ),
                    category="replenishment",
                    priority=(
                        "high"
                        if float(record["lost_sales"]) > 0
                        else "medium"
                    ),
                    title=(
                        "Historical replenishment recommendation: "
                        f"Product {record['product_id']}"
                    ),
                    explanation=(
                        f"Historical simulation recommends {action}. "
                        f"Recorded lost sales: {record['lost_sales']}."
                    ),
                    recommended_action=(
                        f"Review the historical recommendation: {action}. "
                        "Validate it against current operational data "
                        "before making any business decision."
                    ),
                    evidence=[
                        DecisionEvidence(
                            metric="Average daily demand",
                            observed_value=float(record["avg_daily_demand"]),
                            explanation="Historical simulated daily demand.",
                        ),
                        DecisionEvidence(
                            metric="Recommended reorder point",
                            observed_value=float(
                                record["recommended_reorder_point"]
                            ),
                            explanation="Historical simulated reorder point.",
                        ),
                        DecisionEvidence(
                            metric="Lost sales",
                            observed_value=float(record["lost_sales"]),
                            explanation="Lost sales in the historical simulation.",
                        ),
                    ],
                    entity_type="historical_product",
                    entity_id=str(record["product_id"]),
                    data_source="Historical Olist inventory simulation",
                    limitations=[
                        "Not linked to internal PostgreSQL product IDs.",
                        "Based on historical simulation assumptions.",
                        "Must not be treated as a live inventory recommendation.",
                    ],
                )
            )

        return recommendations

    @staticmethod
    def _aggregate_demand_recommendations(
        predictor: DemandForecastingPredictor,
    ) -> list:
        """Create a system-level recommendation from aggregate demand."""
        forecast_result = predictor.forecast(horizon_days=14)
        forecast = forecast_result["forecast"]

        if not forecast:
            return []

        total_demand = sum(
            float(item["predicted_demand"])
            for item in forecast
        )
        average_daily_demand = total_demand / len(forecast)

        if total_demand <= 0:
            return []

        return [
            DecisionRecommendation(
                decision_id="aggregate-demand-outlook",
                category="demand_risk",
                priority="medium",
                title="Review upcoming aggregate demand",
                explanation=(
                    f"The model forecasts {total_demand:.2f} aggregate "
                    f"demand units over {len(forecast)} days, averaging "
                    f"{average_daily_demand:.2f} units per day."
                ),
                recommended_action=(
                    "Review aggregate demand trends and validate the "
                    "forecast against current orders and operational data "
                    "before adjusting procurement or inventory plans."
                ),
                evidence=[
                    DecisionEvidence(
                        metric="Total forecast demand",
                        observed_value=round(total_demand, 2),
                        explanation=(
                            "Sum of predicted aggregate daily demand over "
                            "the forecast horizon."
                        ),
                    ),
                    DecisionEvidence(
                        metric="Average forecast daily demand",
                        observed_value=round(average_daily_demand, 2),
                        explanation=(
                            "Average predicted aggregate demand per day."
                        ),
                    ),
                    DecisionEvidence(
                        metric="Forecast horizon",
                        observed_value=len(forecast),
                        explanation="Number of forecast days.",
                    ),
                ],
                entity_type="system",
                entity_id="aggregate-demand",
                data_source="Historical Olist aggregate demand forecast",
                limitations=[
                    forecast_result["prediction_note"],
                    "Forecast is aggregate and cannot identify product-level demand.",
                    "Historical forecast is not a live operational demand signal.",
                ],
            )
        ]

    @staticmethod
    def generate_recommendations(
        db: Session,
        inventory_predictor: InventoryOptimizationPredictor | None = None,
        demand_predictor: DemandForecastingPredictor | None = None,
    ) -> DecisionIntelligenceResponse:
        recommendations = []

        recommendations.extend(
            DecisionEngine._supplier_recommendations(db)
        )

        recommendations.extend(
            DecisionEngine._inventory_recommendations(db)
        )

        if inventory_predictor is not None:
            recommendations.extend(
                DecisionEngine._historical_replenishment_recommendations(
                    inventory_predictor
                )
            )

        if demand_predictor is not None:
            recommendations.extend(
                DecisionEngine._aggregate_demand_recommendations(
                    demand_predictor
                )
            )

        priority_order = {
            "critical": 0,
            "high": 1,
            "medium": 2,
            "low": 3,
        }

        recommendations.sort(
            key=lambda item: (
                priority_order[item.priority],
                item.category,
                item.decision_id,
            )
        )

        counts = {
            priority: sum(
                item.priority == priority
                for item in recommendations
            )
            for priority in priority_order
        }

        return DecisionIntelligenceResponse(
            total_recommendations=len(recommendations),
            critical_count=counts["critical"],
            high_count=counts["high"],
            medium_count=counts["medium"],
            low_count=counts["low"],
            recommendations=recommendations,
            generated_by=DecisionEngine.GENERATED_BY,
            data_note=DecisionEngine.DATA_NOTE,
        )
