"""Hybrid digester anomaly detection and cross-sensor root-cause engine.

Combines a multivariate IsolationForest trained on 10 deterministic normal
operation runs (1,680 hours total) with rolling/derivative feature engineering
and cross-sensor physical consistency rules. Returns strictly raw English
category and action codes with zero user-facing prose.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data.constants import RANDOM_SEED, TELEMETRY_RAW_COLUMNS
from src.data.telemetry_simulator import generate_normal_training_telemetry

ANOMALY_FEATURE_COLUMNS: tuple[str, ...] = (
    "temperature_c",
    "ph",
    "pressure_mbar",
    "ch4_pct",
    "fos_tac",
    "ph_delta_6h",
    "temp_slope_6h",
    "fostac_rolling_12h",
    "ch4_drop_rate_6h",
)

RISK_LEVELS: tuple[str, ...] = ("normal", "warning", "critical")

DIAGNOSIS_CODES: tuple[str, ...] = (
    "normal_operation",
    "acidosis_onset",
    "ph_sensor_drift",
    "heater_failure",
    "unclassified_anomaly",
)

ACTION_CODES_BY_DIAGNOSIS: dict[str, tuple[str, ...]] = {
    "acidosis_onset": (
        "reduce_feeding_rate_30pct",
        "pause_high_acid_feedstocks",
        "add_alkalinity_buffer",
        "verify_fos_tac_lab_sample",
    ),
    "ph_sensor_drift": (
        "do_not_halt_feeding",
        "calibrate_ph_probe",
        "inspect_probe_biofouling",
        "cross_check_handheld_ph",
    ),
    "heater_failure": (
        "inspect_chp_heat_exchanger",
        "check_circulation_pumps",
        "activate_backup_boiler",
        "reduce_olr_during_thermal_recovery",
    ),
    "normal_operation": (
        "maintain_current_ration",
        "continue_routine_monitoring",
    ),
    "unclassified_anomaly": (
        "inspect_scada_telemetry",
        "perform_manual_lab_check",
    ),
}


@dataclass(frozen=True)
class EarlyWarningAssessment:
    """Structured diagnostic and operator action-code assessment for telemetry."""

    risk_level: str
    diagnosis_code: str
    action_codes: tuple[str, ...]
    ml_anomaly_count: int
    recent_ml_anomaly_ratio: float
    latest_anomaly_score: float
    first_warning_hour: int | None
    first_critical_hour: int | None
    latest_metrics: dict[str, float]
    enriched_telemetry: pd.DataFrame


def engineer_telemetry_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add rolling mean and 6-hour rate-of-change features without NaN gaps."""
    missing = [col for col in TELEMETRY_RAW_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required telemetry columns: {missing}")
    if df.empty:
        raise ValueError("Telemetry DataFrame must contain at least one row.")

    out = df.copy()
    out["ph_delta_6h"] = out["ph"] - out["ph"].shift(6).bfill()
    out["temp_slope_6h"] = (
        out["temperature_c"] - out["temperature_c"].shift(6).bfill()
    ) / 6.0
    out["fostac_rolling_12h"] = out["fos_tac"].rolling(window=12, min_periods=1).mean()
    out["ch4_drop_rate_6h"] = (
        out["ch4_pct"].shift(6).bfill() - out["ch4_pct"]
    ) / 6.0
    return out


def _classify_state(
    temperature_c: float,
    ph: float,
    ch4_pct: float,
    fos_tac: float,
    ph_delta_6h: float,
    temp_slope_6h: float,
    fostac_rolling_12h: float,
    ch4_drop_rate_6h: float,
    ml_anomaly_ratio: float,
) -> tuple[str, str]:
    """Classify a single telemetry state into (diagnosis_code, risk_level)."""
    # 1. Acidosis onset (biochemical cascade: elevated FOS/TAC + CH4 drop + pH drop)
    if (
        (fos_tac >= 0.50 or fostac_rolling_12h >= 0.48)
        and ch4_pct <= 51.0
        and ph <= 6.75
    ):
        return "acidosis_onset", "critical"

    if (fostac_rolling_12h >= 0.40 or fos_tac >= 0.42) and (
        ch4_pct <= 53.0 or ch4_drop_rate_6h >= 0.12 or ph <= 6.85
    ):
        return "acidosis_onset", "warning"

    # 2. Isolated pH probe drift (pH drops while FOS/TAC, CH4%, and T stay healthy)
    if (
        (ph <= 6.80 or (ph_delta_6h <= -0.15 and ph <= 6.85))
        and fostac_rolling_12h < 0.36
        and ch4_pct >= 54.0
        and temperature_c >= 37.0
    ):
        return "ph_sensor_drift", "warning"

    # 3. Thermal / heater failure
    if temperature_c < 35.5:
        return "heater_failure", "critical"

    if temperature_c < 37.0 or (temp_slope_6h <= -0.12 and temperature_c < 37.5):
        return "heater_failure", "warning"

    # 4. Sustained multivariate ML anomaly without a specific single-rule signature
    if ml_anomaly_ratio >= 0.50:
        return "unclassified_anomaly", "warning"

    return "normal_operation", "normal"


class DigesterEarlyWarningEngine:
    """Hybrid IsolationForest + cross-sensor rule engine for digester health."""

    def __init__(
        self,
        seed: int = RANDOM_SEED,
        contamination: float = 0.02,
        n_estimators: int = 150,
    ) -> None:
        self.seed = seed
        self.contamination = contamination
        self.n_estimators = n_estimators
        self.pipeline = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "isolation_forest",
                    IsolationForest(
                        n_estimators=n_estimators,
                        contamination=contamination,
                        random_state=seed,
                    ),
                ),
            ]
        )
        self.is_fitted_: bool = False
        self.training_hours_: int = 0

    def fit(
        self,
        training_runs: list[pd.DataFrame] | None = None,
    ) -> DigesterEarlyWarningEngine:
        """Fit IsolationForest on 10 deterministic normal_operation runs (1,680h)."""
        runs = (
            training_runs
            if training_runs is not None
            else generate_normal_training_telemetry(base_seed=self.seed)
        )
        if not runs:
            raise ValueError("training_runs must contain at least one DataFrame.")

        # Engineer rolling features per run to avoid cross-run window leakage.
        engineered_runs = [engineer_telemetry_features(run) for run in runs]
        train_df = pd.concat(engineered_runs, ignore_index=True)

        self.pipeline.fit(train_df[list(ANOMALY_FEATURE_COLUMNS)])
        self.training_hours_ = int(len(train_df))
        self.is_fitted_ = True
        return self

    def assess(
        self,
        telemetry_df: pd.DataFrame,
        window_hours: int = 6,
    ) -> EarlyWarningAssessment:
        """Score hourly telemetry and return raw risk, diagnosis, and action codes."""
        if not self.is_fitted_:
            raise RuntimeError("DigesterEarlyWarningEngine must be fitted before assess().")
        if window_hours < 1:
            raise ValueError("window_hours must be at least 1.")

        enriched = engineer_telemetry_features(telemetry_df)
        features = enriched[list(ANOMALY_FEATURE_COLUMNS)]

        scores = self.pipeline.decision_function(features)
        predictions = self.pipeline.predict(features)

        enriched["anomaly_score"] = scores
        enriched["is_ml_anomaly"] = predictions == -1
        rolling_ratio = (
            enriched["is_ml_anomaly"]
            .astype(float)
            .rolling(window=window_hours, min_periods=1)
            .mean()
        )
        enriched["ml_anomaly_ratio"] = rolling_ratio

        diagnoses: list[str] = []
        risks: list[str] = []
        for row in enriched.itertuples(index=False):
            diag, risk = _classify_state(
                temperature_c=float(row.temperature_c),
                ph=float(row.ph),
                ch4_pct=float(row.ch4_pct),
                fos_tac=float(row.fos_tac),
                ph_delta_6h=float(row.ph_delta_6h),
                temp_slope_6h=float(row.temp_slope_6h),
                fostac_rolling_12h=float(row.fostac_rolling_12h),
                ch4_drop_rate_6h=float(row.ch4_drop_rate_6h),
                ml_anomaly_ratio=float(row.ml_anomaly_ratio),
            )
            diagnoses.append(diag)
            risks.append(risk)

        enriched["diagnosis_code"] = diagnoses
        enriched["risk_level"] = risks

        latest_row = enriched.iloc[-1]
        latest_diagnosis = str(latest_row["diagnosis_code"])
        latest_risk = str(latest_row["risk_level"])
        action_codes = ACTION_CODES_BY_DIAGNOSIS[latest_diagnosis]

        warning_indices = enriched.index[enriched["risk_level"] != "normal"]
        critical_indices = enriched.index[enriched["risk_level"] == "critical"]
        first_warning_hour = (
            int(enriched.index.get_loc(warning_indices[0]))
            if len(warning_indices) > 0
            else None
        )
        first_critical_hour = (
            int(enriched.index.get_loc(critical_indices[0]))
            if len(critical_indices) > 0
            else None
        )

        latest_metrics = {
            col: float(latest_row[col]) for col in ANOMALY_FEATURE_COLUMNS
        }

        return EarlyWarningAssessment(
            risk_level=latest_risk,
            diagnosis_code=latest_diagnosis,
            action_codes=action_codes,
            ml_anomaly_count=int(enriched["is_ml_anomaly"].sum()),
            recent_ml_anomaly_ratio=float(latest_row["ml_anomaly_ratio"]),
            latest_anomaly_score=float(latest_row["anomaly_score"]),
            first_warning_hour=first_warning_hour,
            first_critical_hour=first_critical_hour,
            latest_metrics=latest_metrics,
            enriched_telemetry=enriched,
        )


def train_early_warning_engine(
    seed: int = RANDOM_SEED,
) -> DigesterEarlyWarningEngine:
    """Convenience factory returning a fitted DigesterEarlyWarningEngine instance."""
    return DigesterEarlyWarningEngine(seed=seed).fit()
