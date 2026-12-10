"""Linear programming feedstock ration optimizer (PuLP) with ML digital twin audit.

Combines temperature-adjusted yields from the ML predictor with a linearized
PuLP (CBC) optimization problem enforcing cross-multiplied C/N, dry matter (DM%),
organic loading rate (OLR), feed capacity, CHP capacity, and stock bounds.
Returns only raw status and diagnostic codes; zero user-facing prose.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import pulp

from src.data.constants import (
    BASELINE_RATION,
    FEEDSTOCK_ORDER,
    FEEDSTOCKS,
    PLANT_CONFIG,
    PlantConfig,
)
from src.data.feedstock_generator import compute_ration_chemistry
from src.models.yield_predictor import MethaneYieldPredictor, train_yield_predictor


@dataclass(frozen=True)
class OptimizationInputs:
    """User-configurable economic, thermal, and operational optimization inputs."""

    costs_tl_per_ton: dict[str, float]
    min_tons_day: dict[str, float]
    max_tons_day: dict[str, float]
    target_temperature_c: float = PLANT_CONFIG.optimal_temp_c
    electricity_price_tl_per_kwh: float = PLANT_CONFIG.default_electricity_price_tl
    max_dm_pct: float = PLANT_CONFIG.default_max_dm_pct
    max_olr: float = PLANT_CONFIG.max_olr_kg_vs_m3_day
    min_total_tons: float = PLANT_CONFIG.min_daily_feed_tons
    max_total_tons: float = PLANT_CONFIG.max_daily_feed_tons
    cn_min: float = PLANT_CONFIG.cn_min
    cn_max: float = PLANT_CONFIG.cn_max

    @classmethod
    def default(cls) -> OptimizationInputs:
        """Build OptimizationInputs populated with literature & December 2026 defaults."""
        return cls(
            costs_tl_per_ton={
                code: FEEDSTOCKS[code].default_cost_tl_per_ton
                for code in FEEDSTOCK_ORDER
            },
            min_tons_day={
                code: FEEDSTOCKS[code].default_min_tons_day
                for code in FEEDSTOCK_ORDER
            },
            max_tons_day={
                code: FEEDSTOCKS[code].default_max_tons_day
                for code in FEEDSTOCK_ORDER
            },
        )


@dataclass(frozen=True)
class RationEvaluation:
    """Comprehensive biochemical, LP, and ML-audited economic metrics for a ration."""

    ration: dict[str, float]
    total_tons: float
    dm_pct: float
    olr: float
    cn_ratio: float
    lp_methane_nm3: float
    ml_methane_nm3: float
    lp_vs_ml_delta_pct: float
    electricity_kwh_day: float
    electricity_revenue_tl_day: float
    feedstock_cost_tl_day: float
    net_daily_profit_tl: float
    net_annual_profit_tl: float
    lp_net_daily_profit_tl: float


@dataclass(frozen=True)
class OptimizationResult:
    """Structured result contract returned by the feedstock ration optimizer."""

    status: str
    solver_status: str
    temperature_correction_factor: float
    baseline: RationEvaluation
    optimized: RationEvaluation | None
    methane_uplift_nm3: float | None
    methane_uplift_pct: float | None
    profit_uplift_tl_day: float | None
    profit_uplift_tl_year: float | None
    profit_uplift_pct: float | None
    infeasibility_reason_code: str | None


def evaluate_ration(
    ration: Mapping[str, float],
    inputs: OptimizationInputs,
    predictor: MethaneYieldPredictor,
    temp_factor: float,
    plant: PlantConfig = PLANT_CONFIG,
) -> RationEvaluation:
    """Evaluate a ration using both linear yields and the ML digital twin."""
    clean_ration = {
        code: max(float(ration.get(code, 0.0)), 0.0) for code in FEEDSTOCK_ORDER
    }
    chem = compute_ration_chemistry(clean_ration, plant=plant)

    lp_methane = chem["linear_methane_nm3"] * temp_factor
    ml_methane = predictor.predict_ration(clean_ration, inputs.target_temperature_c)

    if lp_methane > 0.0:
        lp_vs_ml_delta_pct = ((ml_methane - lp_methane) / lp_methane) * 100.0
    else:
        lp_vs_ml_delta_pct = 0.0

    # Both baseline and optimized profit KPIs use the ML digital twin methane
    # prediction for a consistent apples-to-apples comparison.
    ml_kwh = min(
        ml_methane * plant.kwh_el_per_nm3_ch4,
        plant.max_daily_electricity_kwh,
    )
    ml_revenue_tl = ml_kwh * inputs.electricity_price_tl_per_kwh

    lp_kwh = min(
        lp_methane * plant.kwh_el_per_nm3_ch4,
        plant.max_daily_electricity_kwh,
    )
    lp_revenue_tl = lp_kwh * inputs.electricity_price_tl_per_kwh

    feedstock_cost_tl = sum(
        clean_ration[code] * float(inputs.costs_tl_per_ton[code])
        for code in FEEDSTOCK_ORDER
    )

    net_daily_profit_tl = ml_revenue_tl - feedstock_cost_tl
    lp_net_daily_profit_tl = lp_revenue_tl - feedstock_cost_tl

    return RationEvaluation(
        ration=clean_ration,
        total_tons=chem["total_tons"],
        dm_pct=chem["dm_pct"],
        olr=chem["olr"],
        cn_ratio=chem["cn_ratio"],
        lp_methane_nm3=lp_methane,
        ml_methane_nm3=ml_methane,
        lp_vs_ml_delta_pct=lp_vs_ml_delta_pct,
        electricity_kwh_day=ml_kwh,
        electricity_revenue_tl_day=ml_revenue_tl,
        feedstock_cost_tl_day=feedstock_cost_tl,
        net_daily_profit_tl=net_daily_profit_tl,
        net_annual_profit_tl=net_daily_profit_tl * 365.0,
        lp_net_daily_profit_tl=lp_net_daily_profit_tl,
    )


def _has_bounds_conflict(inputs: OptimizationInputs) -> bool:
    """Check whether min/max stock or total feed limits are self-contradictory."""
    if inputs.min_total_tons > inputs.max_total_tons + 1e-9:
        return True
    total_min = 0.0
    total_max = 0.0
    for code in FEEDSTOCK_ORDER:
        low = max(float(inputs.min_tons_day[code]), 0.0)
        high = max(float(inputs.max_tons_day[code]), 0.0)
        if float(inputs.min_tons_day[code]) > float(inputs.max_tons_day[code]) + 1e-9:
            return True
        total_min += low
        total_max += high
    if total_min > inputs.max_total_tons + 1e-9:
        return True
    if total_max + 1e-9 < inputs.min_total_tons:
        return True
    return False


def _solve_single_constraint_probe(
    inputs: OptimizationInputs,
    plant: PlantConfig,
    constraint_kind: str,
) -> bool:
    """Return True if bounds + total feed + a single constraint family is feasible."""
    probe = pulp.LpProblem(f"probe_{constraint_kind}", pulp.LpMinimize)
    x = {
        code: probe.add_variable(
            f"x_{code}",
            lowBound=max(float(inputs.min_tons_day[code]), 0.0),
            upBound=max(float(inputs.max_tons_day[code]), 0.0),
            cat="Continuous",
        )
        for code in FEEDSTOCK_ORDER
    }
    probe += pulp.lpSum(x[code] for code in FEEDSTOCK_ORDER) >= inputs.min_total_tons
    probe += pulp.lpSum(x[code] for code in FEEDSTOCK_ORDER) <= inputs.max_total_tons

    if constraint_kind == "olr":
        probe += (
            pulp.lpSum(FEEDSTOCKS[code].vs_kg_per_ton * x[code] for code in FEEDSTOCK_ORDER)
            / plant.digester_volume_m3
            <= inputs.max_olr
        )
        probe += 0
    elif constraint_kind == "dm":
        probe += (
            pulp.lpSum(
                (FEEDSTOCKS[code].ts_pct - inputs.max_dm_pct) * x[code]
                for code in FEEDSTOCK_ORDER
            )
            <= 0.0
        )
        probe += 0
    elif constraint_kind == "cn":
        probe += (
            pulp.lpSum(
                (
                    FEEDSTOCKS[code].carbon_kg_per_ton
                    - inputs.cn_min * FEEDSTOCKS[code].nitrogen_kg_per_ton
                )
                * x[code]
                for code in FEEDSTOCK_ORDER
            )
            >= 0.0
        )
        probe += (
            pulp.lpSum(
                (
                    FEEDSTOCKS[code].carbon_kg_per_ton
                    - inputs.cn_max * FEEDSTOCKS[code].nitrogen_kg_per_ton
                )
                * x[code]
                for code in FEEDSTOCK_ORDER
            )
            <= 0.0
        )
        probe += 0

    probe.solve(pulp.PULP_CBC_CMD(msg=False))
    return pulp.LpStatus[probe.status] == "Optimal"


def _diagnose_infeasibility(
    inputs: OptimizationInputs,
    plant: PlantConfig,
) -> str:
    """Identify the primary raw infeasibility reason code for operator feedback."""
    if _has_bounds_conflict(inputs):
        return "bounds_conflict"
    if not _solve_single_constraint_probe(inputs, plant, "olr"):
        return "olr_infeasible"
    if not _solve_single_constraint_probe(inputs, plant, "dm"):
        return "dm_infeasible"
    if not _solve_single_constraint_probe(inputs, plant, "cn"):
        return "cn_infeasible"
    return "combined_constraints_infeasible"


def optimize_ration(
    inputs: OptimizationInputs | None = None,
    predictor: MethaneYieldPredictor | None = None,
    baseline_ration: Mapping[str, float] = BASELINE_RATION,
    plant: PlantConfig = PLANT_CONFIG,
) -> OptimizationResult:
    """Solve the linearized PuLP feedstock ration optimization and audit via ML."""
    cfg = inputs if inputs is not None else OptimizationInputs.default()
    ml_model = predictor if predictor is not None else train_yield_predictor(plant=plant)

    alpha = ml_model.temperature_correction_factor(
        cfg.target_temperature_c,
        reference_ration=baseline_ration,
    )
    baseline_eval = evaluate_ration(
        baseline_ration,
        inputs=cfg,
        predictor=ml_model,
        temp_factor=alpha,
        plant=plant,
    )

    if _has_bounds_conflict(cfg):
        return OptimizationResult(
            status="infeasible",
            solver_status="Infeasible",
            temperature_correction_factor=alpha,
            baseline=baseline_eval,
            optimized=None,
            methane_uplift_nm3=None,
            methane_uplift_pct=None,
            profit_uplift_tl_day=None,
            profit_uplift_tl_year=None,
            profit_uplift_pct=None,
            infeasibility_reason_code="bounds_conflict",
        )

    problem = pulp.LpProblem("bioenergy_feedstock_optimization", pulp.LpMaximize)
    x = {
        code: problem.add_variable(
            f"x_{code}",
            lowBound=max(float(cfg.min_tons_day[code]), 0.0),
            upBound=max(float(cfg.max_tons_day[code]), 0.0),
            cat="Continuous",
        )
        for code in FEEDSTOCK_ORDER
    }

    effective_ch4_yield = {
        code: FEEDSTOCKS[code].methane_nm3_per_ton_wet * alpha
        for code in FEEDSTOCK_ORDER
    }

    # Maximize daily gross margin: (Electricity Revenue - Net Feedstock Cost).
    problem += (
        pulp.lpSum(
            (
                effective_ch4_yield[code]
                * plant.kwh_el_per_nm3_ch4
                * cfg.electricity_price_tl_per_kwh
                - float(cfg.costs_tl_per_ton[code])
            )
            * x[code]
            for code in FEEDSTOCK_ORDER
        ),
        "net_daily_gross_margin_tl",
    )

    # 1. Cross-multiplied C/N lower bound: sum((C_i - cn_min * N_i) * x_i) >= 0
    problem += (
        pulp.lpSum(
            (
                FEEDSTOCKS[code].carbon_kg_per_ton
                - cfg.cn_min * FEEDSTOCKS[code].nitrogen_kg_per_ton
            )
            * x[code]
            for code in FEEDSTOCK_ORDER
        )
        >= 0.0,
        "cn_lower_bound",
    )

    # 2. Cross-multiplied C/N upper bound: sum((C_i - cn_max * N_i) * x_i) <= 0
    problem += (
        pulp.lpSum(
            (
                FEEDSTOCKS[code].carbon_kg_per_ton
                - cfg.cn_max * FEEDSTOCKS[code].nitrogen_kg_per_ton
            )
            * x[code]
            for code in FEEDSTOCK_ORDER
        )
        <= 0.0,
        "cn_upper_bound",
    )

    # 3. Cross-multiplied total dry matter ceiling: sum((DM_i - DM_max) * x_i) <= 0
    problem += (
        pulp.lpSum(
            (FEEDSTOCKS[code].ts_pct - cfg.max_dm_pct) * x[code]
            for code in FEEDSTOCK_ORDER
        )
        <= 0.0,
        "dm_upper_bound",
    )

    # 4. Organic loading rate ceiling: sum(VS_wet_i * 1000 * x_i) / V <= OLR_max
    problem += (
        pulp.lpSum(
            FEEDSTOCKS[code].vs_kg_per_ton * x[code] for code in FEEDSTOCK_ORDER
        )
        / plant.digester_volume_m3
        <= cfg.max_olr,
        "olr_upper_bound",
    )

    # 5. Total wet feeding capacity bounds
    problem += (
        pulp.lpSum(x[code] for code in FEEDSTOCK_ORDER) >= cfg.min_total_tons,
        "total_feed_min",
    )
    problem += (
        pulp.lpSum(x[code] for code in FEEDSTOCK_ORDER) <= cfg.max_total_tons,
        "total_feed_max",
    )

    # 6. CHP daily electrical capacity ceiling (1.5 MWe -> 36,000 kWh_el/day)
    problem += (
        pulp.lpSum(
            effective_ch4_yield[code] * plant.kwh_el_per_nm3_ch4 * x[code]
            for code in FEEDSTOCK_ORDER
        )
        <= plant.max_daily_electricity_kwh,
        "chp_electricity_cap",
    )

    problem.solve(pulp.PULP_CBC_CMD(msg=False))
    solver_status = pulp.LpStatus[problem.status]

    if solver_status != "Optimal":
        reason_code = _diagnose_infeasibility(cfg, plant)
        return OptimizationResult(
            status="infeasible",
            solver_status=solver_status,
            temperature_correction_factor=alpha,
            baseline=baseline_eval,
            optimized=None,
            methane_uplift_nm3=None,
            methane_uplift_pct=None,
            profit_uplift_tl_day=None,
            profit_uplift_tl_year=None,
            profit_uplift_pct=None,
            infeasibility_reason_code=reason_code,
        )

    opt_ration = {
        code: round(max(float(pulp.value(x[code]) or 0.0), 0.0), 4)
        for code in FEEDSTOCK_ORDER
    }
    opt_eval = evaluate_ration(
        opt_ration,
        inputs=cfg,
        predictor=ml_model,
        temp_factor=alpha,
        plant=plant,
    )

    methane_uplift_nm3 = opt_eval.ml_methane_nm3 - baseline_eval.ml_methane_nm3
    methane_uplift_pct = (
        (methane_uplift_nm3 / baseline_eval.ml_methane_nm3) * 100.0
        if baseline_eval.ml_methane_nm3 > 0.0
        else 0.0
    )

    profit_uplift_tl_day = opt_eval.net_daily_profit_tl - baseline_eval.net_daily_profit_tl
    profit_uplift_tl_year = profit_uplift_tl_day * 365.0
    if abs(baseline_eval.net_daily_profit_tl) > 1e-6:
        profit_uplift_pct = (
            profit_uplift_tl_day / abs(baseline_eval.net_daily_profit_tl)
        ) * 100.0
    else:
        profit_uplift_pct = 0.0

    return OptimizationResult(
        status="optimal",
        solver_status=solver_status,
        temperature_correction_factor=alpha,
        baseline=baseline_eval,
        optimized=opt_eval,
        methane_uplift_nm3=methane_uplift_nm3,
        methane_uplift_pct=methane_uplift_pct,
        profit_uplift_tl_day=profit_uplift_tl_day,
        profit_uplift_tl_year=profit_uplift_tl_year,
        profit_uplift_pct=profit_uplift_pct,
        infeasibility_reason_code=None,
    )
