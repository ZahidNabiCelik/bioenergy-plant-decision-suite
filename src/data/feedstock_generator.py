"""Deterministic synthetic historical feedstock and methane yield generator.

Produces a literature-grounded multi-year daily dataset capturing non-linear
mesophilic anaerobic digestion dynamics (temperature sensitivity, C/N balance
inhibition, OLR overloading penalties, and co-digestion synergy).
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from src.data.constants import (
    FEEDSTOCK_ORDER,
    FEEDSTOCKS,
    PLANT_CONFIG,
    RANDOM_SEED,
    PlantConfig,
)


def compute_ration_chemistry(
    ration: Mapping[str, float],
    plant: PlantConfig = PLANT_CONFIG,
) -> dict[str, float]:
    """Compute physical and biochemical metrics for a daily feedstock ration."""
    total_tons = sum(float(ration.get(code, 0.0)) for code in FEEDSTOCK_ORDER)
    if total_tons <= 0.0:
        return {
            "total_tons": 0.0,
            "total_dm_tons": 0.0,
            "dm_pct": 0.0,
            "total_vs_kg": 0.0,
            "olr": 0.0,
            "total_carbon_kg": 0.0,
            "total_nitrogen_kg": 0.0,
            "cn_ratio": 0.0,
            "linear_methane_nm3": 0.0,
        }

    total_dm_tons = sum(
        float(ration.get(code, 0.0)) * FEEDSTOCKS[code].ts_pct
        for code in FEEDSTOCK_ORDER
    )
    total_vs_kg = sum(
        float(ration.get(code, 0.0)) * FEEDSTOCKS[code].vs_kg_per_ton
        for code in FEEDSTOCK_ORDER
    )
    total_carbon_kg = sum(
        float(ration.get(code, 0.0)) * FEEDSTOCKS[code].carbon_kg_per_ton
        for code in FEEDSTOCK_ORDER
    )
    total_nitrogen_kg = sum(
        float(ration.get(code, 0.0)) * FEEDSTOCKS[code].nitrogen_kg_per_ton
        for code in FEEDSTOCK_ORDER
    )
    linear_methane_nm3 = sum(
        float(ration.get(code, 0.0)) * FEEDSTOCKS[code].methane_nm3_per_ton_wet
        for code in FEEDSTOCK_ORDER
    )

    cn_ratio = (
        total_carbon_kg / total_nitrogen_kg if total_nitrogen_kg > 0.0 else 0.0
    )
    return {
        "total_tons": total_tons,
        "total_dm_tons": total_dm_tons,
        "dm_pct": total_dm_tons / total_tons,
        "total_vs_kg": total_vs_kg,
        "olr": total_vs_kg / plant.digester_volume_m3,
        "total_carbon_kg": total_carbon_kg,
        "total_nitrogen_kg": total_nitrogen_kg,
        "cn_ratio": cn_ratio,
        "linear_methane_nm3": linear_methane_nm3,
    }


def temperature_response_factor(
    temp_c: float | np.ndarray,
    optimal_temp_c: float = PLANT_CONFIG.optimal_temp_c,
) -> float | np.ndarray:
    """Asymmetric mesophilic temperature response factor peaking at 38.5 C."""
    is_scalar = np.isscalar(temp_c)
    arr = np.asarray(temp_c, dtype=float)
    diff = arr - optimal_temp_c
    factor = np.where(
        diff <= 0.0,
        np.exp(-0.0095 * np.square(diff)),
        np.exp(-0.0150 * np.square(diff)),
    )
    factor = np.clip(factor, 0.45, 1.0)
    return float(factor) if is_scalar else factor


def cn_response_factor(cn_ratio: float | np.ndarray) -> float | np.ndarray:
    """Biochemical C/N inhibition factor (1.0 inside [20, 30])."""
    is_scalar = np.isscalar(cn_ratio)
    arr = np.asarray(cn_ratio, dtype=float)
    factor = np.ones_like(arr, dtype=float)

    low_mask = arr < 20.0
    high_mask = arr > 30.0
    factor = np.where(low_mask, np.exp(-0.015 * np.square(20.0 - arr)), factor)
    factor = np.where(high_mask, np.exp(-0.008 * np.square(arr - 30.0)), factor)
    factor = np.clip(factor, 0.45, 1.0)
    return float(factor) if is_scalar else factor


def olr_response_factor(olr: float | np.ndarray) -> float | np.ndarray:
    """Organic loading rate penalty factor capturing VFA inhibition above 4.5."""
    is_scalar = np.isscalar(olr)
    arr = np.asarray(olr, dtype=float)
    factor = np.ones_like(arr, dtype=float)

    transition_mask = (arr > 4.3) & (arr <= 4.5)
    overload_mask = arr > 4.5
    factor = np.where(
        transition_mask,
        1.0 - 0.10 * ((arr - 4.3) / 0.2),
        factor,
    )
    factor = np.where(
        overload_mask,
        0.98 * np.exp(-0.18 * np.square(arr - 4.5)),
        factor,
    )
    factor = np.clip(factor, 0.40, 1.0)
    return float(factor) if is_scalar else factor


def codigestion_synergy_factor(
    cow_manure: float | np.ndarray,
    corn_silage: float | np.ndarray,
    food_waste: float | np.ndarray,
    poultry_manure: float | np.ndarray,
    agri_residue: float | np.ndarray,
) -> float | np.ndarray:
    """Co-digestion buffering synergy bonus (1.00 to 1.04) for balanced rations."""
    is_scalar = all(
        np.isscalar(v)
        for v in (cow_manure, corn_silage, food_waste, poultry_manure, agri_residue)
    )
    cow = np.asarray(cow_manure, dtype=float)
    silage = np.asarray(corn_silage, dtype=float)
    food = np.asarray(food_waste, dtype=float)
    poultry = np.asarray(poultry_manure, dtype=float)
    agri = np.asarray(agri_residue, dtype=float)

    total = np.maximum(cow + silage + food + poultry + agri, 1e-6)
    cow_share = cow / total
    co_substrate_share = (silage + food + agri) / total

    # Smooth bell-shaped synergy peaking when cattle manure provides buffering
    # (~55% share) alongside energy/carbon co-substrates (~35% share).
    cow_score = np.exp(-0.5 * np.square((cow_share - 0.58) / 0.16))
    cosub_score = np.exp(-0.5 * np.square((co_substrate_share - 0.35) / 0.15))
    synergy = 1.0 + 0.04 * cow_score * cosub_score
    return float(synergy) if is_scalar else synergy


def generate_historical_feedstock_data(
    n_days: int = 730,
    seed: int = RANDOM_SEED,
    plant: PlantConfig = PLANT_CONFIG,
    start_date: str = "2025-01-01",
) -> pd.DataFrame:
    """Generate deterministic synthetic daily feedstock and methane yield records."""
    if n_days < 30:
        raise ValueError("n_days must be at least 30 to support train/test splits.")

    rng = np.random.default_rng(seed)

    cow = rng.uniform(42.0, 84.0, size=n_days)
    silage = rng.uniform(0.0, 22.0, size=n_days)
    food = rng.uniform(0.0, 17.0, size=n_days)
    poultry = rng.uniform(0.0, 14.0, size=n_days)
    agri = rng.uniform(0.0, 22.0, size=n_days)

    # Scale down rows that exceed max daily wet feed capacity with small margin.
    raw_total = cow + silage + food + poultry + agri
    cap_limit = plant.max_daily_feed_tons * 1.05
    scale = np.where(raw_total > cap_limit, cap_limit / raw_total, 1.0)
    cow = np.round(cow * scale, 2)
    silage = np.round(silage * scale, 2)
    food = np.round(food * scale, 2)
    poultry = np.round(poultry * scale, 2)
    agri = np.round(agri * scale, 2)

    # Majority of days operate near mesophilic range with ~20% thermal excursions.
    nominal_temps = rng.normal(loc=plant.optimal_temp_c, scale=0.85, size=n_days)
    excursion_temps = rng.uniform(33.0, 42.0, size=n_days)
    excursion_mask = rng.random(size=n_days) < 0.22
    temperature_c = np.round(
        np.clip(np.where(excursion_mask, excursion_temps, nominal_temps), 33.0, 42.0),
        2,
    )

    total_tons = cow + silage + food + poultry + agri
    total_dm_tons = (
        cow * FEEDSTOCKS["cow_manure"].ts_pct
        + silage * FEEDSTOCKS["corn_silage"].ts_pct
        + food * FEEDSTOCKS["food_waste"].ts_pct
        + poultry * FEEDSTOCKS["poultry_manure"].ts_pct
        + agri * FEEDSTOCKS["agri_residue"].ts_pct
    )
    dm_pct = total_dm_tons / np.maximum(total_tons, 1e-6)

    total_vs_kg = (
        cow * FEEDSTOCKS["cow_manure"].vs_kg_per_ton
        + silage * FEEDSTOCKS["corn_silage"].vs_kg_per_ton
        + food * FEEDSTOCKS["food_waste"].vs_kg_per_ton
        + poultry * FEEDSTOCKS["poultry_manure"].vs_kg_per_ton
        + agri * FEEDSTOCKS["agri_residue"].vs_kg_per_ton
    )
    olr = total_vs_kg / plant.digester_volume_m3

    total_c = (
        cow * FEEDSTOCKS["cow_manure"].carbon_kg_per_ton
        + silage * FEEDSTOCKS["corn_silage"].carbon_kg_per_ton
        + food * FEEDSTOCKS["food_waste"].carbon_kg_per_ton
        + poultry * FEEDSTOCKS["poultry_manure"].carbon_kg_per_ton
        + agri * FEEDSTOCKS["agri_residue"].carbon_kg_per_ton
    )
    total_n = (
        cow * FEEDSTOCKS["cow_manure"].nitrogen_kg_per_ton
        + silage * FEEDSTOCKS["corn_silage"].nitrogen_kg_per_ton
        + food * FEEDSTOCKS["food_waste"].nitrogen_kg_per_ton
        + poultry * FEEDSTOCKS["poultry_manure"].nitrogen_kg_per_ton
        + agri * FEEDSTOCKS["agri_residue"].nitrogen_kg_per_ton
    )
    cn_ratio = total_c / np.maximum(total_n, 1e-6)

    linear_methane = (
        cow * FEEDSTOCKS["cow_manure"].methane_nm3_per_ton_wet
        + silage * FEEDSTOCKS["corn_silage"].methane_nm3_per_ton_wet
        + food * FEEDSTOCKS["food_waste"].methane_nm3_per_ton_wet
        + poultry * FEEDSTOCKS["poultry_manure"].methane_nm3_per_ton_wet
        + agri * FEEDSTOCKS["agri_residue"].methane_nm3_per_ton_wet
    )

    f_temp = temperature_response_factor(temperature_c, plant.optimal_temp_c)
    f_cn = cn_response_factor(cn_ratio)
    f_olr = olr_response_factor(olr)
    f_syn = codigestion_synergy_factor(cow, silage, food, poultry, agri)

    expected_methane = linear_methane * f_temp * f_cn * f_olr * f_syn
    noise = rng.normal(loc=1.0, scale=0.018, size=n_days)
    methane_nm3_day = np.maximum(expected_methane * noise, 0.0)

    dates = pd.date_range(start=start_date, periods=n_days, freq="D")
    return pd.DataFrame(
        {
            "date": dates,
            "cow_manure": cow,
            "corn_silage": silage,
            "food_waste": food,
            "poultry_manure": poultry,
            "agri_residue": agri,
            "temperature_c": temperature_c,
            "total_tons": np.round(total_tons, 2),
            "cn_ratio": np.round(cn_ratio, 3),
            "dm_pct": np.round(dm_pct, 4),
            "olr": np.round(olr, 3),
            "linear_methane_nm3": np.round(linear_methane, 2),
            "methane_nm3_day": np.round(methane_nm3_day, 2),
        }
    )
