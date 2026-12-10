"""Unit tests for Phase 1 data constants, feedstock generator, and telemetry simulator."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data.constants import (
    BASELINE_RATION,
    FEEDSTOCK_ORDER,
    FEEDSTOCKS,
    NORMAL_TRAINING_RUNS,
    PLANT_CONFIG,
    RANDOM_SEED,
    REFERENCE_EUR_TO_TL,
    TELEMETRY_HOURS_DEFAULT,
    TELEMETRY_RAW_COLUMNS,
    TELEMETRY_SCENARIOS,
)
from src.data.feedstock_generator import (
    cn_response_factor,
    compute_ration_chemistry,
    generate_historical_feedstock_data,
    olr_response_factor,
    temperature_response_factor,
)
from src.data.telemetry_simulator import (
    generate_normal_training_telemetry,
    generate_telemetry,
)


def test_constants_and_december_2026_economics() -> None:
    """Verify plant scale, FX rate, and literature feedstock parameters."""
    assert RANDOM_SEED == 42
    assert REFERENCE_EUR_TO_TL == pytest.approx(55.50)
    assert PLANT_CONFIG.chp_capacity_kwe == pytest.approx(1500.0)
    assert PLANT_CONFIG.digester_volume_m3 == pytest.approx(3000.0)
    assert PLANT_CONFIG.max_daily_feed_tons == pytest.approx(120.0)
    assert PLANT_CONFIG.default_electricity_price_tl == pytest.approx(5.80)
    assert PLANT_CONFIG.default_ch4_revenue_tl_per_nm3 == pytest.approx(22.55214, rel=1e-4)

    assert tuple(FEEDSTOCKS.keys()) == FEEDSTOCK_ORDER
    assert len(FEEDSTOCKS) == 5

    expected_costs = {
        "cow_manure": 175.0,
        "corn_silage": 1950.0,
        "food_waste": -75.0,
        "poultry_manure": 260.0,
        "agri_residue": 465.0,
    }
    for code, cost_tl in expected_costs.items():
        assert FEEDSTOCKS[code].default_cost_tl_per_ton == pytest.approx(cost_tl)

    # Gate fee support: food_waste defaults to negative cost and allows negative range.
    assert FEEDSTOCKS["food_waste"].default_cost_tl_per_ton < 0.0
    assert FEEDSTOCKS["food_waste"].cost_min_tl_per_ton == pytest.approx(-700.0)
    assert FEEDSTOCKS["food_waste"].cost_max_tl_per_ton == pytest.approx(900.0)

    # Spot-check biochemical derived metrics.
    assert FEEDSTOCKS["cow_manure"].vs_wet_pct == pytest.approx(0.068)
    assert FEEDSTOCKS["cow_manure"].methane_nm3_per_ton_wet == pytest.approx(14.28)
    assert FEEDSTOCKS["corn_silage"].methane_nm3_per_ton_wet == pytest.approx(103.36)
    assert FEEDSTOCKS["food_waste"].methane_nm3_per_ton_wet == pytest.approx(81.00)
    assert FEEDSTOCKS["poultry_manure"].cn_ratio == pytest.approx(8.0)
    assert FEEDSTOCKS["agri_residue"].cn_ratio == pytest.approx(40.0)


def test_baseline_ration_is_biochemically_feasible() -> None:
    """Baseline ration must satisfy all plant constraints and stock bounds."""
    chem = compute_ration_chemistry(BASELINE_RATION)
    assert chem["total_tons"] == pytest.approx(100.0)
    assert PLANT_CONFIG.min_daily_feed_tons <= chem["total_tons"] <= PLANT_CONFIG.max_daily_feed_tons
    assert PLANT_CONFIG.cn_min <= chem["cn_ratio"] <= PLANT_CONFIG.cn_max
    assert chem["dm_pct"] <= PLANT_CONFIG.default_max_dm_pct
    assert chem["olr"] <= PLANT_CONFIG.max_olr_kg_vs_m3_day

    for code, amount in BASELINE_RATION.items():
        spec = FEEDSTOCKS[code]
        assert spec.default_min_tons_day <= amount <= spec.default_max_tons_day


def test_historical_feedstock_generator_determinism_and_physics() -> None:
    """Verify historical dataset schema, determinism, and biological response curves."""
    df1 = generate_historical_feedstock_data(n_days=730, seed=RANDOM_SEED)
    df2 = generate_historical_feedstock_data(n_days=730, seed=RANDOM_SEED)

    assert len(df1) == 730
    expected_cols = [
        "date",
        "cow_manure",
        "corn_silage",
        "food_waste",
        "poultry_manure",
        "agri_residue",
        "temperature_c",
        "total_tons",
        "cn_ratio",
        "dm_pct",
        "olr",
        "linear_methane_nm3",
        "methane_nm3_day",
    ]
    assert list(df1.columns) == expected_cols
    pd.testing.assert_frame_equal(df1, df2)
    assert (df1["methane_nm3_day"] > 0.0).all()
    assert df1["temperature_c"].between(33.0, 42.0).all()

    # Physical response curves must penalize off-design regimes.
    assert temperature_response_factor(38.5) == pytest.approx(1.0)
    assert temperature_response_factor(33.5) < temperature_response_factor(38.5)
    assert temperature_response_factor(42.0) < temperature_response_factor(38.5)

    assert cn_response_factor(25.0) == pytest.approx(1.0)
    assert cn_response_factor(12.0) < 1.0
    assert cn_response_factor(38.0) < 1.0

    assert olr_response_factor(3.8) == pytest.approx(1.0)
    assert olr_response_factor(5.8) < 1.0


def test_telemetry_simulator_schema_and_determinism() -> None:
    """All 4 scenarios must follow the schema and produce deterministic streams."""
    for scenario in TELEMETRY_SCENARIOS:
        df_a = generate_telemetry(scenario=scenario, hours=TELEMETRY_HOURS_DEFAULT, seed=RANDOM_SEED)
        df_b = generate_telemetry(scenario=scenario, hours=TELEMETRY_HOURS_DEFAULT, seed=RANDOM_SEED)
        assert list(df_a.columns) == list(TELEMETRY_RAW_COLUMNS)
        assert len(df_a) == TELEMETRY_HOURS_DEFAULT
        assert not df_a.isna().any().any()
        pd.testing.assert_frame_equal(df_a, df_b)

    with pytest.raises(ValueError):
        generate_telemetry(scenario="unknown_fault")


def test_telemetry_scenario_physical_signatures() -> None:
    """Verify distinct cross-sensor signatures across the 4 simulated scenarios."""
    normal = generate_telemetry("normal_operation")
    heater = generate_telemetry("heater_failure")
    acidosis = generate_telemetry("acidosis_onset")
    drift = generate_telemetry("ph_sensor_drift")

    # Normal stays inside mesophilic healthy bands throughout the tail window.
    normal_tail = normal.tail(24)
    assert normal_tail["temperature_c"].mean() == pytest.approx(38.5, abs=0.4)
    assert normal_tail["ph"].mean() == pytest.approx(7.12, abs=0.06)
    assert normal_tail["fos_tac"].mean() == pytest.approx(0.28, abs=0.03)
    assert normal_tail["ch4_pct"].mean() == pytest.approx(56.5, abs=0.8)

    # Heater failure drops temperature markedly below 36 C.
    heater_tail = heater.tail(12)
    assert heater_tail["temperature_c"].mean() < 34.5
    assert heater_tail["ch4_pct"].mean() < normal_tail["ch4_pct"].mean() - 3.0

    # Acidosis onset elevates FOS/TAC and drops CH4% and pH while temperature stays stable.
    acid_tail = acidosis.tail(12)
    assert acid_tail["fos_tac"].mean() > 0.50
    assert acid_tail["ch4_pct"].mean() < 49.0
    assert acid_tail["ph"].mean() < 6.65
    assert acid_tail["temperature_c"].mean() == pytest.approx(38.5, abs=0.5)

    # Leading indicator check: FOS/TAC crosses 0.36 before pH drops below 6.90.
    fostac_cross_idx = acidosis.index[acidosis["fos_tac"] > 0.36][0]
    ph_cross_idx = acidosis.index[acidosis["ph"] < 6.90][0]
    assert fostac_cross_idx < ph_cross_idx

    # pH sensor drift lowers ONLY pH; FOS/TAC, CH4%, and temperature remain normal.
    drift_tail = drift.tail(12)
    assert drift_tail["ph"].mean() < 6.60
    assert drift_tail["fos_tac"].mean() == pytest.approx(0.28, abs=0.03)
    assert drift_tail["ch4_pct"].mean() == pytest.approx(56.5, abs=0.8)
    assert drift_tail["temperature_c"].mean() == pytest.approx(38.5, abs=0.4)


def test_normal_training_telemetry_multi_run_generation() -> None:
    """Training telemetry generator must produce 10 distinct deterministic runs (1,680h)."""
    runs_a = generate_normal_training_telemetry()
    runs_b = generate_normal_training_telemetry()

    assert len(runs_a) == NORMAL_TRAINING_RUNS == 10
    total_hours = sum(len(df) for df in runs_a)
    assert total_hours == 1680

    for df_a, df_b in zip(runs_a, runs_b):
        pd.testing.assert_frame_equal(df_a, df_b)
        assert list(df_a.columns) == list(TELEMETRY_RAW_COLUMNS)

    # Ensure runs are genuinely distinct rather than identical copies.
    assert not runs_a[0]["ph"].equals(runs_a[1]["ph"])
