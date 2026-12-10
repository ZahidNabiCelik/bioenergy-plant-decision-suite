"""Deterministic hourly digester telemetry simulator for four field scenarios.

Generates synthetic hourly sensor streams (`temperature_c`, `ph`,
`pressure_mbar`, `ch4_pct`, `fos_tac`) under four raw scenario codes:
- `normal_operation`
- `heater_failure`
- `acidosis_onset`
- `ph_sensor_drift`
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.constants import (
    NORMAL_TRAINING_RUNS,
    RANDOM_SEED,
    TELEMETRY_HOURS_DEFAULT,
    TELEMETRY_RAW_COLUMNS,
    TELEMETRY_SCENARIOS,
)


def _sigmoid_ramp(
    idx: np.ndarray,
    onset: float,
    midpoint_offset: float,
    steepness: float,
) -> np.ndarray:
    """Smooth 0->1 transition starting after `onset`."""
    z = (idx - (onset + midpoint_offset)) / max(steepness, 1e-6)
    ramp = 1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0)))
    return np.where(idx < onset, 0.0, ramp)


def generate_telemetry(
    scenario: str = "normal_operation",
    hours: int = TELEMETRY_HOURS_DEFAULT,
    seed: int = RANDOM_SEED,
    start_timestamp: str = "2026-12-01 00:00:00",
) -> pd.DataFrame:
    """Generate deterministic hourly telemetry for a specified digester scenario."""
    if scenario not in TELEMETRY_SCENARIOS:
        raise ValueError(
            f"Unsupported scenario '{scenario}'. Expected one of {TELEMETRY_SCENARIOS}."
        )
    if hours < 24:
        raise ValueError("hours must be at least 24.")

    rng = np.random.default_rng(seed)
    idx = np.arange(hours, dtype=float)
    timestamps = pd.date_range(start=start_timestamp, periods=hours, freq="h")

    # Gentle diurnal cycle + AR(1)-smoothed sensor noise for realistic baseline.
    diurnal = np.sin(2.0 * np.pi * idx / 24.0)
    temperature_c = 38.5 + 0.14 * diurnal + rng.normal(0.0, 0.12, size=hours)
    ph = 7.12 + 0.015 * diurnal + rng.normal(0.0, 0.018, size=hours)
    pressure_mbar = 28.0 + 0.70 * diurnal + rng.normal(0.0, 0.65, size=hours)
    ch4_pct = 56.5 + 0.30 * diurnal + rng.normal(0.0, 0.30, size=hours)
    fos_tac = 0.28 + 0.006 * diurnal + rng.normal(0.0, 0.008, size=hours)

    onset = float(min(72, hours // 2))

    if scenario == "heater_failure":
        thermal_ramp = _sigmoid_ramp(idx, onset=onset, midpoint_offset=18.0, steepness=9.0)
        bio_lag_ramp = _sigmoid_ramp(idx, onset=onset + 6.0, midpoint_offset=22.0, steepness=10.0)
        temperature_c -= 5.3 * thermal_ramp
        ch4_pct -= 5.0 * bio_lag_ramp
        fos_tac += 0.09 * bio_lag_ramp
        ph -= 0.18 * bio_lag_ramp
        pressure_mbar -= 4.5 * bio_lag_ramp

    elif scenario == "acidosis_onset":
        # Leading indicator: FOS/TAC climbs first, followed by CH4 drop, then pH collapse.
        fostac_ramp = _sigmoid_ramp(idx, onset=onset, midpoint_offset=16.0, steepness=8.0)
        ch4_ramp = _sigmoid_ramp(idx, onset=onset + 8.0, midpoint_offset=18.0, steepness=8.0)
        ph_ramp = _sigmoid_ramp(idx, onset=onset + 14.0, midpoint_offset=20.0, steepness=8.0)
        fos_tac += 0.30 * fostac_ramp
        ch4_pct -= 10.0 * ch4_ramp
        ph -= 0.67 * ph_ramp
        pressure_mbar -= 5.5 * ch4_ramp

    elif scenario == "ph_sensor_drift":
        # Calibration drift affects ONLY the pH probe; biological parameters stay nominal.
        drift_ramp = _sigmoid_ramp(idx, onset=onset, midpoint_offset=18.0, steepness=8.5)
        ph -= 0.72 * drift_ramp

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "temperature_c": np.round(np.clip(temperature_c, 25.0, 48.0), 2),
            "ph": np.round(np.clip(ph, 5.2, 8.5), 3),
            "pressure_mbar": np.round(np.clip(pressure_mbar, 10.0, 50.0), 2),
            "ch4_pct": np.round(np.clip(ch4_pct, 35.0, 68.0), 2),
            "fos_tac": np.round(np.clip(fos_tac, 0.10, 1.20), 3),
        }
    )
    return df[list(TELEMETRY_RAW_COLUMNS)]


def generate_normal_training_telemetry(
    n_runs: int = NORMAL_TRAINING_RUNS,
    hours_per_run: int = TELEMETRY_HOURS_DEFAULT,
    base_seed: int = RANDOM_SEED,
) -> list[pd.DataFrame]:
    """Generate multiple deterministic normal_operation runs for IsolationForest training."""
    if n_runs < 1:
        raise ValueError("n_runs must be at least 1.")

    base_start = pd.Timestamp("2026-09-01 00:00:00")
    runs: list[pd.DataFrame] = []
    for run_idx in range(n_runs):
        run_start = (base_start + pd.Timedelta(hours=hours_per_run * run_idx)).strftime(
            "%Y-%m-%d %H:%M:%S"
        )
        runs.append(
            generate_telemetry(
                scenario="normal_operation",
                hours=hours_per_run,
                seed=base_seed + 1000 + run_idx,
                start_timestamp=run_start,
            )
        )
    return runs
