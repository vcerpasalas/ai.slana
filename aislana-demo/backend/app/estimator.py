"""AI step: estimate a missing conductivity (λ) from density and composition.

A small scikit-learn model trained on the materials catalog:
log(λ) ~ log(density) + log(density)² + category.
The result is always shown as an estimate with a range, never as a measured value.
"""

import math

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler


class ConductivityEstimator:
    def __init__(self) -> None:
        self.model: Pipeline | None = None
        self.categories: list[str] = []
        self.rmse_log: float = 0.0
        self.n_samples: int = 0

    @staticmethod
    def _features(densities, categories):
        return np.array(
            [[math.log(d), c] for d, c in zip(densities, categories)], dtype=object
        )

    def fit(self, densities: list[float], categories: list[str], conductivities: list[float]) -> None:
        X = self._features(densities, categories)
        y = np.log(np.array(conductivities, dtype=float))
        pre = ColumnTransformer([
            ("density", Pipeline([("poly", PolynomialFeatures(2, include_bias=False)), ("scale", StandardScaler())]), [0]),
            ("category", OneHotEncoder(handle_unknown="ignore"), [1]),
        ])
        self.model = Pipeline([("pre", pre), ("ridge", Ridge(alpha=1.0))])
        # Leave-one-out error, so the app can report how uncertain the estimate is
        pred = cross_val_predict(self.model, X, y, cv=LeaveOneOut())
        self.rmse_log = float(np.sqrt(np.mean((pred - y) ** 2)))
        self.model.fit(X, y)
        self.categories = sorted(set(categories))
        self.n_samples = len(y)

    def estimate(self, density: float, category: str) -> dict:
        if self.model is None:
            raise RuntimeError("Estimator is not trained")
        if density <= 0:
            raise ValueError("Density must be greater than 0")
        log_pred = float(self.model.predict(self._features([density], [category]))[0])
        return {
            "conductivity_w_mk": round(math.exp(log_pred), 4),
            "low": round(math.exp(log_pred - self.rmse_log), 4),
            "high": round(math.exp(log_pred + self.rmse_log), 4),
            "trained_on": self.n_samples,
            "method": "Ridge regression on log(density) and category (scikit-learn)",
        }


estimator = ConductivityEstimator()
