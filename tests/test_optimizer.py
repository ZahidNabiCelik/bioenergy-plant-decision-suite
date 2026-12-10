"""Unit tests for Phase 2 ML yield predictor and PuLP feedstock optimizer."""

from __future__ import annotations

import pytest

from src.data.constants import BASELINE_RATION, FEEDSTOCK_ORDER, FEEDSTOCKS, PLANT_CONFIG
from src.models.optimizer import OptimizationInputs, optimize_ration
from src.models.yield_predictor import FEATURE_COLUMNS, train_yield_predictor


def test_yield_predictor_metrics_determinism_and_temp_correction() -> None:
    """GradientBoosting digital twin must fit accurately and penalize thermal drops."""
    predictor_a = train_yield_predictor()
    predictor_b = train_yield_predictor()

    assert predictor_a.is_fitted_
    assert predictor_a.metrics_ is not None
    assert predictor_a.metrics_.r2_score >= 0.90
    assert predictor_a.metrics_.mae_nm3 > 0.0
    assert predictor_a.metrics_.rmse_nm3 >= predictor_a.metrics_.mae_nm3
    assert predictor_a.metrics_.train_size + predictor_a.metrics_.test_size == 730

    pred_a = predictor_a.predict_ration(BASELINE_RATION, 38.5)
    pred_b = predictor_b.predict_ration(BASELINE_RATION, 38.5)
    assert pred_a == pytest.approx(pred_b)
    assert pred_a > 3000.0

    alpha_opt = predictor_a.temperature_correction_factor(38.5)
    alpha_cold = predictor_a.temperature_correction_factor(34.0)
    assert alpha_opt == pytest.approx(1.0, abs=1e-4)
    assert 0.50 <= alpha_cold < 0.92

    importances = predictor_a.feature_importances()
    assert tuple(importances.keys()) == FEATURE_COLUMNS
    assert sum(importances.values()) == pytest.approx(1.0, abs=1e-4)


def test_optimizer_default_scenario_constraints_and_ml_profit_uplift() -> None:
    """Default optimal solution must obey all linearized constraints and lift ML profit."""
    predictor = train_yield_predictor()
    result = optimize_ration(predictor=predictor)

    assert result.status == "optimal"
    assert result.solver_status == "Optimal"
    assert result.infeasibility_reason_code is None
    assert result.optimized is not None

    opt = result.optimized
    base = result.baseline

    # Linearized biochemical & physical constraints
    assert PLANT_CONFIG.cn_min - 1e-3 <= opt.cn_ratio <= PLANT_CONFIG.cn_max + 1e-3
    assert opt.dm_pct <= PLANT_CONFIG.default_max_dm_pct + 1e-4
    assert opt.olr <= PLANT_CONFIG.max_olr_kg_vs_m3_day + 1e-3
    assert PLANT_CONFIG.min_daily_feed_tons - 1e-3 <= opt.total_tons <= PLANT_CONFIG.max_daily_feed_tons + 1e-3
    assert opt.electricity_kwh_day <= PLANT_CONFIG.max_daily_electricity_kwh + 1e-3

    for code in FEEDSTOCK_ORDER:
        spec = FEEDSTOCKS[code]
        assert spec.default_min_tons_day - 1e-4 <= opt.ration[code] <= spec.default_max_tons_day + 1e-4

    # Consistent ML-audited profit comparison + LP transparency field
    assert opt.net_daily_profit_tl > base.net_daily_profit_tl
    assert opt.net_annual_profit_tl == pytest.approx(opt.net_daily_profit_tl * 365.0)
    assert result.profit_uplift_tl_day == pytest.approx(
        opt.net_daily_profit_tl - base.net_daily_profit_tl
    )
    assert result.profit_uplift_pct is not None and result.profit_uplift_pct > 0.0
    assert opt.lp_net_daily_profit_tl != opt.net_daily_profit_tl


def test_optimizer_cn_cross_multiplied_linearization() -> None:
    """Cross-multiplied C/N constraints must hold even under extreme pricing pressure."""
    predictor = train_yield_predictor()

    # Make low-C/N poultry_manure (C/N=8) artificially ultra-cheap and abundant.
    low_cn_pressure = OptimizationInputs(
        costs_tl_per_ton={
            "cow_manure": 300.0,
            "corn_silage": 2200.0,
            "food_waste": 100.0,
            "poultry_manure": 10.0,
            "agri_residue": 500.0,
        },
        min_tons_day={code: 0.0 for code in FEEDSTOCK_ORDER},
        max_tons_day={
            "cow_manure": 80.0,
            "corn_silage": 20.0,
            "food_waste": 15.0,
            "poultry_manure": 50.0,
            "agri_residue": 35.0,
        },
    )
    res_low = optimize_ration(inputs=low_cn_pressure, predictor=predictor)
    assert res_low.status == "optimal"
    assert res_low.optimized is not None
    assert res_low.optimized.cn_ratio >= 20.0 - 1e-3

    # Force high-carbon corn_silage / agri_residue dominance to verify C/N <= 30.
    high_cn_pressure = OptimizationInputs(
        costs_tl_per_ton={
            "cow_manure": 600.0,
            "corn_silage": 50.0,
            "food_waste": 600.0,
            "poultry_manure": 600.0,
            "agri_residue": 50.0,
        },
        min_tons_day={
            "cow_manure": 10.0,
            "corn_silage": 15.0,
            "food_waste": 0.0,
            "poultry_manure": 0.0,
            "agri_residue": 15.0,
        },
        max_tons_day={
            "cow_manure": 60.0,
            "corn_silage": 30.0,
            "food_waste": 20.0,
            "poultry_manure": 20.0,
            "agri_residue": 30.0,
        },
    )
    res_high = optimize_ration(inputs=high_cn_pressure, predictor=predictor)
    assert res_high.status == "optimal"
    assert res_high.optimized is not None
    assert res_high.optimized.cn_ratio <= 30.0 + 1e-3


def test_optimizer_dm_and_olr_tight_constraints() -> None:
    """Tightened DM% and OLR limits must be strictly enforced by the LP solver."""
    predictor = train_yield_predictor()
    tight_inputs = OptimizationInputs(
        costs_tl_per_ton=OptimizationInputs.default().costs_tl_per_ton,
        min_tons_day=OptimizationInputs.default().min_tons_day,
        max_tons_day=OptimizationInputs.default().max_tons_day,
        max_dm_pct=0.125,
        max_olr=3.5,
    )
    result = optimize_ration(inputs=tight_inputs, predictor=predictor)

    assert result.status == "optimal"
    assert result.optimized is not None
    assert result.optimized.dm_pct <= 0.125 + 1e-4
    assert result.optimized.olr <= 3.5 + 1e-3


def test_optimizer_food_waste_gate_fee_negative_cost() -> None:
    """Negative food_waste cost (gate fee) must reduce net cost and boost profit."""
    predictor = train_yield_predictor()
    defaults = OptimizationInputs.default()

    gate_fee_inputs = OptimizationInputs(
        costs_tl_per_ton={**defaults.costs_tl_per_ton, "food_waste": -450.0},
        min_tons_day=defaults.min_tons_day,
        max_tons_day=defaults.max_tons_day,
    )
    paid_waste_inputs = OptimizationInputs(
        costs_tl_per_ton={**defaults.costs_tl_per_ton, "food_waste": 850.0},
        min_tons_day=defaults.min_tons_day,
        max_tons_day=defaults.max_tons_day,
    )

    res_gate = optimize_ration(inputs=gate_fee_inputs, predictor=predictor)
    res_paid = optimize_ration(inputs=paid_waste_inputs, predictor=predictor)

    assert res_gate.status == "optimal" and res_gate.optimized is not None
    assert res_paid.status == "optimal" and res_paid.optimized is not None

    assert res_gate.optimized.ration["food_waste"] >= res_paid.optimized.ration["food_waste"]
    assert res_gate.optimized.feedstock_cost_tl_day < res_paid.optimized.feedstock_cost_tl_day
    assert res_gate.optimized.net_daily_profit_tl > res_paid.optimized.net_daily_profit_tl


def test_optimizer_temperature_excursion_reduces_output() -> None:
    """Off-design reactor temperature (34 C) must reduce alpha(T) and methane output."""
    predictor = train_yield_predictor()
    defaults = OptimizationInputs.default()

    res_nominal = optimize_ration(
        inputs=OptimizationInputs(
            costs_tl_per_ton=defaults.costs_tl_per_ton,
            min_tons_day=defaults.min_tons_day,
            max_tons_day=defaults.max_tons_day,
            target_temperature_c=38.5,
        ),
        predictor=predictor,
    )
    res_cold = optimize_ration(
        inputs=OptimizationInputs(
            costs_tl_per_ton=defaults.costs_tl_per_ton,
            min_tons_day=defaults.min_tons_day,
            max_tons_day=defaults.max_tons_day,
            target_temperature_c=34.0,
        ),
        predictor=predictor,
    )

    assert res_nominal.optimized is not None and res_cold.optimized is not None
    assert res_cold.temperature_correction_factor < res_nominal.temperature_correction_factor
    assert res_cold.optimized.lp_methane_nm3 < res_nominal.optimized.lp_methane_nm3
    assert res_cold.optimized.ml_methane_nm3 < res_nominal.optimized.ml_methane_nm3


def test_optimizer_infeasible_scenarios_return_raw_codes() -> None:
    """Infeasible input combinations must return status='infeasible' and raw reason codes."""
    predictor = train_yield_predictor()
    defaults = OptimizationInputs.default()

    # 1. Bounds conflict (min > max)
    bounds_conflict = OptimizationInputs(
        costs_tl_per_ton=defaults.costs_tl_per_ton,
        min_tons_day={**defaults.min_tons_day, "cow_manure": 90.0},
        max_tons_day={**defaults.max_tons_day, "cow_manure": 60.0},
    )
    res_bounds = optimize_ration(inputs=bounds_conflict, predictor=predictor)
    assert res_bounds.status == "infeasible"
    assert res_bounds.optimized is None
    assert res_bounds.infeasibility_reason_code == "bounds_conflict"

    # 2. C/N infeasible (only cow_manure allowed: DM=8.5%<=14%, OLR<=4.5, but C/N=17 < 20)
    cn_impossible = OptimizationInputs(
        costs_tl_per_ton=defaults.costs_tl_per_ton,
        min_tons_day={
            "cow_manure": 40.0,
            "corn_silage": 0.0,
            "food_waste": 0.0,
            "poultry_manure": 0.0,
            "agri_residue": 0.0,
        },
        max_tons_day={
            "cow_manure": 60.0,
            "corn_silage": 0.0,
            "food_waste": 0.0,
            "poultry_manure": 0.0,
            "agri_residue": 0.0,
        },
    )
    res_cn = optimize_ration(inputs=cn_impossible, predictor=predictor)
    assert res_cn.status == "infeasible"
    assert res_cn.optimized is None
    assert res_cn.infeasibility_reason_code == "cn_infeasible"

    # 3. DM infeasible (high-DM silage forced above DM ceiling)
    dm_impossible = OptimizationInputs(
        costs_tl_per_ton=defaults.costs_tl_per_ton,
        min_tons_day={
            "cow_manure": 0.0,
            "corn_silage": 35.0,
            "food_waste": 0.0,
            "poultry_manure": 0.0,
            "agri_residue": 0.0,
        },
        max_tons_day={
            "cow_manure": 10.0,
            "corn_silage": 50.0,
            "food_waste": 10.0,
            "poultry_manure": 10.0,
            "agri_residue": 10.0,
        },
        max_dm_pct=0.12,
    )
    res_dm = optimize_ration(inputs=dm_impossible, predictor=predictor)
    assert res_dm.status == "infeasible"
    assert res_dm.optimized is None
    assert res_dm.infeasibility_reason_code == "dm_infeasible"

    # 4. OLR infeasible (minimum feed exceeds ultra-tight OLR ceiling)
    olr_impossible = OptimizationInputs(
        costs_tl_per_ton=defaults.costs_tl_per_ton,
        min_tons_day=defaults.min_tons_day,
        max_tons_day=defaults.max_tons_day,
        max_olr=1.0,
    )
    res_olr = optimize_ration(inputs=olr_impossible, predictor=predictor)
    assert res_olr.status == "infeasible"
    assert res_olr.optimized is None
    assert res_olr.infeasibility_reason_code == "olr_infeasible"
