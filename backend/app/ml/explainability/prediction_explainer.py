import pandas as pd

from app.ml.explainability.demand_explainer import DemandExplainer


class PredictionExplainer:
    """Explain individual demand predictions using linear contributions."""

    def __init__(self):
        self.explainer = DemandExplainer()
        self.model = self.explainer.model
        self.features = self.explainer.features

    def explain(self, feature_values: dict) -> dict:
        missing = set(self.features) - set(feature_values)

        if missing:
            raise ValueError(
                f"Missing required features: {sorted(missing)}"
            )

        values = pd.DataFrame(
            [[feature_values[name] for name in self.features]],
            columns=self.features,
        )

        prediction = float(self.model.predict(values)[0])

        contributions = [
            {
                "feature": name,
                "value": float(feature_values[name]),
                "coefficient": float(coefficient),
                "contribution": float(feature_values[name] * coefficient),
            }
            for name, coefficient in zip(
                self.features,
                self.model.coef_,
            )
        ]

        contributions.sort(
            key=lambda item: abs(item["contribution"]),
            reverse=True,
        )

        reconstructed = (
            float(self.model.intercept_)
            + sum(item["contribution"] for item in contributions)
        )

        return {
            "predicted_demand": round(prediction, 4),
            "intercept": round(float(self.model.intercept_), 4),
            "contributions": [
                {
                    **item,
                    "value": round(item["value"], 4),
                    "coefficient": round(item["coefficient"], 4),
                    "contribution": round(item["contribution"], 4),
                }
                for item in contributions
            ],
            "reconstructed_prediction": round(reconstructed, 4),
            "reconstruction_error": round(
                abs(prediction - reconstructed),
                10,
            ),
            "explanation_method": "Linear feature contributions",
        }
