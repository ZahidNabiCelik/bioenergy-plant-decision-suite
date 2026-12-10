"""Machine learning methane yield predictor (Non-Linear Digital Twin).

Trains a GradientBoostingRegressor on literature-grounded synthetic historical
digester data to capture non-linear temperature, C/N, OLR, and co-digestion
dynamics. Returns only numeric metrics and predictions; zero user-facing text.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

from src.data.constants import (
    BASELINE_RATION,
    FEEDSTOCK_ORDER,
    PLANT_CONFIG,
    RANDOM_SEED,
    PlantConfig,
)
from src.data.feedstock_generator import (
    compute_ration_chemistry,
    generate_historical_feedstock_data,
)

FEATURE_COLUMNS: tuple[str, ...] = (
    "cow_manure",
    "corn_silage",
    "food_waste",
    "poultry_manure",
    "agri_residue",
    "temperature_c",
    "cn_ratio",
    "dm_pct",
    "olr",
)

TARGET_COLUMN: str = "methane_nm3_day"


@dataclass(frozen=True)
class YieldModelMetrics:
    """Out-of-sample regression evaluation metrics for the ML yield predictor."""

    r2_score: float
    mae_nm3: float
    rmse_nm3: float
    train_size: int
    test_size: int


class MethaneYieldPredictor:
    """Gradient boosting digital twin for daily methane yield estimation."""

    def __init__(
        self,
        seed: int = RANDOM_SEED,
        plant: PlantConfig = PLANT_CONFIG,
    ) -> None:
        self.seed = seed
        self.plant = plant
        self.model = GradientBoostingRegressor(
            n_estimators=180,
            learning_rate=0.06,
            max_depth=4,
            subsample=0.85,
            random_state=seed,
        )
        self.is_fitted_: bool = False
        self.metrics_: YieldModelMetrics | None = None

    def fit(
        self,
        df: pd.DataFrame | None = None,
        test_size: float = 0.20,
    ) -> MethaneYieldPredictor:
        """Fit the regressor on historical feedstock data and compute holdout metrics."""
        data = (
            df
            if df is not None
            else generate_historical_feedstock_data(seed=self.seed, plant=self.plant)
        )
        features = data[list(FEATURE_COLUMNS)]
        target = data[TARGET_COLUMN]

        x_train, x_test, y_train, y_test = train_test_split(
            features,
            target,
            test_size=test_size,
            random_state=self.seed,
        )

        self.model.fit(x_train, y_train)
        y_pred = self.model.predict(x_test)

        self.metrics_ = YieldModelMetrics(
            r2_score=float(r2_score(y_test, y_pred)),
            mae_nm3=float(mean_absolute_error(y_test, y_pred)),
            rmse_nm3=float(root_mean_squared_error(y_test, y_pred)),
            train_size=int(len(x_train)),
            test_size=int(len(x_test)),
        )
        self.is_fitted_ = True
        return self

    def predict_ration(
        self,
        ration: Mapping[str, float],
        temperature_c: float,
    ) -> float:
        """Predict daily methane production (Nm3/day) for a ration and temperature."""
        if not self.is_fitted_:
            raise RuntimeError("MethaneYieldPredictor must be fitted before prediction.")

        chemistry = compute_ration_chemistry(ration, plant=self.plant)
        if chemistry["total_tons"] <= 0.0:
            return 0.0

        row = {code: float(ration.get(code, 0.0)) for code in FEEDSTOCK_ORDER}
        row["temperature_c"] = float(temperature_c)
        row["cn_ratio"] = chemistry["cn_ratio"]
        row["dm_pct"] = chemistry["dm_pct"]
        row["olr"] = chemistry["olr"]

        frame = pd.DataFrame([row], columns=list(FEATURE_COLUMNS))
        prediction = float(self.model.predict(frame)[0])
        return max(prediction, 0.0)

    def temperature_correction_factor(
        self,
        temperature_c: float,
        reference_ration: Mapping[str, float] = BASELINE_RATION,
    ) -> float:
        """Compute normalized temperature yield multiplier alpha(T) relative to 38.5 C."""
        if not self.is_fitted_:
            raise RuntimeError("MethaneYieldPredictor must be fitted before computing factor.")

        nominal_pred = self.predict_ration(reference_ration, self.plant.optimal_temp_c)
        if nominal_pred <= 0.0:
            return 1.0

        target_pred = self.predict_ration(reference_ration, float(temperature_c))
        ratio = target_pred / nominal_pred
        return float(np.clip(ratio, 0.50, 1.10))

    def feature_importances(self) -> dict[str, float]:
        """Return normalized feature importances keyed by feature name."""
        if not self.is_fitted_:
            raise RuntimeError("MethaneYieldPredictor must be fitted before reading importances.")

        return {
            col: float(imp)
            for col, imp in zip(FEATURE_COLUMNS, self.model.feature_importances_)
        }


def train_yield_predictor(
    df: pd.DataFrame | None = None,
    seed: int = RANDOM_SEED,
    plant: PlantConfig = PLANT_CONFIG,
) -> MethaneYieldPredictor:
    """Convenience factory returning a fitted MethaneYieldPredictor instance."""
    return MethaneYieldPredictor(seed=seed, plant=plant).fit(df=df)
