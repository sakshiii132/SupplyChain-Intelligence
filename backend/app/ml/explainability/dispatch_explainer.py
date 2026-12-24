from pathlib import Path

import pandas as pd
from app.ml.prediction.dispatch_delay_predictor import (
    DispatchDelayPredictor,
)


class DispatchExplainer:
    """Explain dispatch-delay Random Forest feature importance."""

    def __init__(self, artifact_dir: Path | None = None):
        self.predictor = DispatchDelayPredictor(
            artifact_dir=artifact_dir
        )

        self.model = self.predictor.model
        self.features = self.predictor.features
        self.metadata = self.predictor.metadata

        if not hasattr(self.model, "named_steps"):
            raise ValueError("Expected a preprocessing model pipeline.")

        if "preprocessor" not in self.model.named_steps:
            raise ValueError("Pipeline is missing its preprocessor step.")

        if "classifier" not in self.model.named_steps:
            raise ValueError("Pipeline is missing its classifier step.")

        self.preprocessor = self.model.named_steps["preprocessor"]
        self.classifier = self.model.named_steps["classifier"]

        if not hasattr(self.classifier, "feature_importances_"):
            raise ValueError(
                "Classifier does not expose feature importances."
            )

        self.transformed_features = list(
            self.preprocessor.get_feature_names_out()
        )

        self.importances = self.classifier.feature_importances_

        if len(self.transformed_features) != len(self.importances):
            raise ValueError(
                "Transformed feature count does not match importance count."
            )

    def get_feature_importance(self) -> pd.DataFrame:
        """Aggregate encoded feature importance to original input features."""

        feature_groups = {
            name: list(columns)
            for name, _, columns in self.preprocessor.transformers_
            if name in {"numeric", "categorical"}
        }

        numeric_features = set(feature_groups.get("numeric", []))
        categorical_features = set(feature_groups.get("categorical", []))

        records = []

        for feature in self.features:
            if feature in numeric_features:
                expected_name = f"numeric__{feature}"

                matching_indices = [
                    index
                    for index, name in enumerate(self.transformed_features)
                    if name == expected_name
                ]

            elif feature in categorical_features:
                expected_prefix = f"categorical__{feature}_"

                matching_indices = [
                    index
                    for index, name in enumerate(self.transformed_features)
                    if name.startswith(expected_prefix)
                ]

            else:
                raise ValueError(
                    f"Unable to map transformed features to '{feature}'."
                )

            if not matching_indices:
                raise ValueError(
                    f"No transformed features found for '{feature}'."
                )

            importance = sum(
                float(self.importances[index])
                for index in matching_indices
            )

            records.append({
                "feature": feature,
                "importance": importance,
                "encoded_feature_count": len(matching_indices),
            })

        result = pd.DataFrame(records)

        result = result.sort_values(
            "importance",
            ascending=False,
        ).reset_index(drop=True)

        result.insert(
            0,
            "importance_rank",
            range(1, len(result) + 1),
        )

        return result.round(6)

    def get_model_summary(self) -> dict:
        importance = self.get_feature_importance()

        return {
            "model_name": self.metadata["model_name"],
            "model_task": self.metadata["task"],
            "original_feature_count": len(self.features),
            "transformed_feature_count": len(self.transformed_features),
            "classification_threshold": self.predictor.threshold,
            "top_features": importance.head(5).to_dict(
                orient="records"
            ),
            "explanation_method": (
                "Aggregated Random Forest impurity-based feature importance"
            ),
            "limitations": (
                "Feature importance is a global measure based on "
                "impurity reduction. It does not explain individual "
                "predictions, establish causality, or indicate the "
                "direction of a feature's effect."
            ),
        }
