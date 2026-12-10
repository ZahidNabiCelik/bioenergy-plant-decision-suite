"""Unit tests for Phase 3 hybrid digester early warning engine."""

from __future__ import annotations

import re

import pandas as pd

from src.data.constants import TELEMETRY_SCENARIOS
from src.data.telemetry_simulator import generate_telemetry
from src.models.anomaly_detector import (
    ACTION_CODES_BY_DIAGNOSIS,
    ANOMALY_FEATURE_COLUMNS,
    DIAGNOSIS_CODES,
    RISK_LEVELS,
    engineer_telemetry_features,
    train_early_warning_engine,
)

SNAKE_CASE_PATTERN = re.compile(r"^[a-z0-9_]+$")


def test_feature_engineering_columns_and_no_nans() -> None:
    """Rolling and derivative features must be computed cleanly without NaN gaps."""
    acidosis = engineer_telemetry_features(generate_telemetry("acidosis_onset"))
    heater = engineer_telemetry_features(generate_telemetry("heater_failure"))

    for col in ANOMALY_FEATURE_COLUMNS:
        assert col in acidosis.columns
        assert not acidosis[col].isna().any()

    assert acidosis["fostac_rolling_12h"].iloc[-1] > acidosis["fostac_rolling_12h"].iloc[0] + 0.15
    assert acidosis["ch4_drop_rate_6h"].max() > 0.15
    assert heater["temp_slope_6h"].min() < -0.10


def test_engine_trains_deterministically_on_1680_hours() -> None:
    """Engine must train on 10 normal runs (1,680 hours) and behave deterministically."""
    engine_a = train_early_warning_engine()
    engine_b = train_early_warning_engine()

    assert engine_a.is_fitted_
    assert engine_a.training_hours_ == 1680

    acidosis = generate_telemetry("acidosis_onset")
    res_a = engine_a.assess(acidosis)
    res_b = engine_b.assess(acidosis)

    assert res_a.risk_level == res_b.risk_level
    assert res_a.diagnosis_code == res_b.diagnosis_code
    assert res_a.action_codes == res_b.action_codes
    assert res_a.ml_anomaly_count == res_b.ml_anomaly_count
    pd.testing.assert_frame_equal(res_a.enriched_telemetry, res_b.enriched_telemetry)


def test_normal_operation_classification() -> None:
    """Healthy telemetry must remain normal with zero critical alarms."""
    engine = train_early_warning_engine()
    res = engine.assess(generate_telemetry("normal_operation"))

    assert res.risk_level == "normal"
    assert res.diagnosis_code == "normal_operation"
    assert res.action_codes == ACTION_CODES_BY_DIAGNOSIS["normal_operation"]
    assert res.first_critical_hour is None
    assert "maintain_current_ration" in res.action_codes


def test_heater_failure_classification() -> None:
    """Thermal drop must trigger warning before escalating to critical heater failure."""
    engine = train_early_warning_engine()
    res = engine.assess(generate_telemetry("heater_failure"))

    assert res.diagnosis_code == "heater_failure"
    assert res.risk_level == "critical"
    assert res.first_warning_hour is not None
    assert res.first_critical_hour is not None
    assert res.first_warning_hour < res.first_critical_hour
    assert "inspect_chp_heat_exchanger" in res.action_codes
    assert "activate_backup_boiler" in res.action_codes
    assert res.ml_anomaly_count > 10


def test_acidosis_onset_classification_and_early_warning() -> None:
    """Acidosis cascade must trigger early warning before reaching critical stage."""
    engine = train_early_warning_engine()
    res = engine.assess(generate_telemetry("acidosis_onset"))

    assert res.diagnosis_code == "acidosis_onset"
    assert res.risk_level == "critical"
    assert res.first_warning_hour is not None
    assert res.first_critical_hour is not None
    assert res.first_warning_hour < res.first_critical_hour
    assert "reduce_feeding_rate_30pct" in res.action_codes
    assert "pause_high_acid_feedstocks" in res.action_codes
    assert "add_alkalinity_buffer" in res.action_codes
    assert res.ml_anomaly_count > 15


def test_ph_sensor_drift_distinguished_from_acidosis() -> None:
    """pH probe drift must stay warning (never critical) and advise NOT halting feed."""
    engine = train_early_warning_engine()
    res = engine.assess(generate_telemetry("ph_sensor_drift"))

    assert res.diagnosis_code == "ph_sensor_drift"
    assert res.risk_level == "warning"
    assert res.first_critical_hour is None
    assert not (res.enriched_telemetry["risk_level"] == "critical").any()
    assert "do_not_halt_feeding" in res.action_codes
    assert "calibrate_ph_probe" in res.action_codes
    assert res.ml_anomaly_count > 10


def test_unclassified_anomaly_fallback() -> None:
    """Sustained multivariate excursion outside single rules must trigger fallback warning."""
    engine = train_early_warning_engine()
    df = generate_telemetry("normal_operation").copy()
    # Multivariate excursion (high pressure + elevated temp + elevated CH4%)
    # that stays outside single-fault rules.
    df.loc[df.index[-12:], "pressure_mbar"] = 48.0
    df.loc[df.index[-12:], "temperature_c"] = 41.2
    df.loc[df.index[-12:], "ch4_pct"] = 63.0

    res = engine.assess(df)
    assert res.diagnosis_code == "unclassified_anomaly"
    assert res.risk_level == "warning"
    assert res.action_codes == ACTION_CODES_BY_DIAGNOSIS["unclassified_anomaly"]


def test_all_returned_codes_are_raw_snake_case() -> None:
    """Business logic must emit strictly raw English snake_case codes with zero prose."""
    engine = train_early_warning_engine()
    for scenario in TELEMETRY_SCENARIOS:
        res = engine.assess(generate_telemetry(scenario))
        assert res.risk_level in RISK_LEVELS
        assert res.diagnosis_code in DIAGNOSIS_CODES
        assert SNAKE_CASE_PATTERN.match(res.risk_level)
        assert SNAKE_CASE_PATTERN.match(res.diagnosis_code)
        assert len(res.action_codes) >= 2
        for code in res.action_codes:
            assert SNAKE_CASE_PATTERN.match(code)
