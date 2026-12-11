from app.services.supplier_delivery_service import SupplierDeliveryService


class SupplierRiskService:
    """
    Explainable, rule-based supplier risk scoring.

    This is an operational risk score, not an ML prediction.
    """

    WEIGHTS = {
        "late_delivery": 0.40,
        "fulfilment_shortfall": 0.30,
        "delay_severity": 0.20,
        "outstanding_orders": 0.10,
    }

    MIN_COMPLETED_DELIVERIES = 5

    @staticmethod
    def classify_risk(score: float) -> str:
        if score < 30:
            return "low"
        if score < 60:
            return "medium"
        return "high"

    @staticmethod
    def calculate_risk(deliveries: list) -> dict:
        performance = (
            SupplierDeliveryService.calculate_supplier_performance(
                deliveries
            )
        )

        completed = performance["completed_orders"]

        if completed == 0:
            return {
                "risk_score": None,
                "risk_level": "insufficient_data",
                "confidence": "insufficient_data",
                "completed_deliveries": 0,
                "risk_factors": {
                    "late_delivery_penalty": None,
                    "fulfilment_shortfall_penalty": None,
                    "delay_severity_penalty": None,
                    "outstanding_orders_penalty": None,
                },
                "message": "No completed deliveries available for risk assessment.",
            }

        late_rate = (
            performance["late_deliveries"] / completed
        ) * 100

        fulfilment_rate = performance["quantity_fulfilment_rate"]

        average_delay = performance["average_delay_days"]

        outstanding = (
            performance["pending_orders"]
            + performance["partially_received_orders"]
        )

        eligible_orders = (
            performance["total_orders"]
            - performance["cancelled_orders"]
        )

        outstanding_rate = (
            outstanding / eligible_orders * 100
            if eligible_orders else 0
        )

        late_penalty = min(late_rate, 100)

        fulfilment_penalty = (
            100 - fulfilment_rate
            if fulfilment_rate is not None else None
        )

        delay_penalty = (
            min(average_delay / 30 * 100, 100)
            if average_delay is not None else None
        )

        outstanding_penalty = min(outstanding_rate, 100)

        factors = {
            "late_delivery_penalty": round(late_penalty, 2),
            "fulfilment_shortfall_penalty": (
                round(fulfilment_penalty, 2)
                if fulfilment_penalty is not None else None
            ),
            "delay_severity_penalty": (
                round(delay_penalty, 2)
                if delay_penalty is not None else None
            ),
            "outstanding_orders_penalty": round(
                outstanding_penalty, 2
            ),
        }

        weighted_score = (
            late_penalty * 0.40
            + (fulfilment_penalty or 0) * 0.30
            + (delay_penalty or 0) * 0.20
            + outstanding_penalty * 0.10
        )

        score = round(min(max(weighted_score, 0), 100), 2)

        return {
            "risk_score": score,
            "risk_level": SupplierRiskService.classify_risk(score),
            "confidence": (
                "low"
                if completed < SupplierRiskService.MIN_COMPLETED_DELIVERIES
                else "based_on_minimum_history"
            ),
            "completed_deliveries": completed,
            "risk_factors": factors,
            "message": (
                "Risk score is calculated from recorded supplier delivery history."
            ),
        }

