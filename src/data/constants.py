"""Literature-grounded constants and plant configuration parameters.

All identifiers, category codes, and configuration attributes are strictly in
English and contain zero user-facing UI prose. Financial scale references use
Turkish Lira (TL) as the primary optimization currency with an approximate
EUR reference rate for December 2026.
"""

from __future__ import annotations

from dataclasses import dataclass

RANDOM_SEED: int = 42

REFERENCE_EUR_TO_TL: float = 55.50
REFERENCE_FX_PERIOD: str = "2026-12"

FEEDSTOCK_ORDER: tuple[str, ...] = (
    "cow_manure",
    "corn_silage",
    "food_waste",
    "poultry_manure",
    "agri_residue",
)

TELEMETRY_SCENARIOS: tuple[str, ...] = (
    "normal_operation",
    "heater_failure",
    "acidosis_onset",
    "ph_sensor_drift",
)

TELEMETRY_RAW_COLUMNS: tuple[str, ...] = (
    "timestamp",
    "temperature_c",
    "ph",
    "pressure_mbar",
    "ch4_pct",
    "fos_tac",
)

TELEMETRY_HOURS_DEFAULT: int = 168
NORMAL_TRAINING_RUNS: int = 10


@dataclass(frozen=True)
class PlantConfig:
    """Reference mesophilic anaerobic digestion and CHP plant specification."""

    chp_capacity_kwe: float = 1500.0
    max_daily_electricity_kwh: float = 36000.0
    digester_volume_m3: float = 3000.0
    min_daily_feed_tons: float = 30.0
    max_daily_feed_tons: float = 120.0
    optimal_temp_c: float = 38.5
    temp_min_c: float = 37.0
    temp_max_c: float = 40.0
    cn_min: float = 20.0
    cn_max: float = 30.0
    default_max_dm_pct: float = 0.14
    max_olr_kg_vs_m3_day: float = 4.5
    ch4_thermal_kwh_per_nm3: float = 9.97
    chp_electrical_efficiency: float = 0.39
    default_electricity_price_tl: float = 5.80
    electricity_price_min_tl: float = 3.50
    electricity_price_max_tl: float = 9.00

    @property
    def kwh_el_per_nm3_ch4(self) -> float:
        """Electrical energy (kWh_el) generated per Nm3 of CH4."""
        return self.ch4_thermal_kwh_per_nm3 * self.chp_electrical_efficiency

    @property
    def default_ch4_revenue_tl_per_nm3(self) -> float:
        """Default gross electricity revenue (TL) per Nm3 of CH4."""
        return self.kwh_el_per_nm3_ch4 * self.default_electricity_price_tl


@dataclass(frozen=True)
class FeedstockSpec:
    """Biochemical and economic specification for a single feedstock item."""

    code: str
    ts_pct: float
    vs_of_ts_pct: float
    carbon_kg_per_ton: float
    nitrogen_kg_per_ton: float
    bmp_nm3_per_ton_vs: float
    default_cost_tl_per_ton: float
    cost_min_tl_per_ton: float
    cost_max_tl_per_ton: float
    default_min_tons_day: float
    default_max_tons_day: float

    @property
    def vs_wet_pct(self) -> float:
        """Volatile solids fraction on a wet-weight basis (0 to 1)."""
        return self.ts_pct * self.vs_of_ts_pct

    @property
    def vs_kg_per_ton(self) -> float:
        """Volatile solids mass in kg per wet ton."""
        return self.vs_wet_pct * 1000.0

    @property
    def cn_ratio(self) -> float:
        """Intrinsic carbon-to-nitrogen mass ratio."""
        return self.carbon_kg_per_ton / self.nitrogen_kg_per_ton

    @property
    def methane_nm3_per_ton_wet(self) -> float:
        """Literature biomethane potential in Nm3 CH4 per wet ton."""
        return self.vs_wet_pct * self.bmp_nm3_per_ton_vs

    @property
    def default_cost_eur_approx(self) -> float:
        """Approximate unit cost in EUR using the December 2026 reference FX."""
        return self.default_cost_tl_per_ton / REFERENCE_EUR_TO_TL


PLANT_CONFIG = PlantConfig()

FEEDSTOCKS: dict[str, FeedstockSpec] = {
    "cow_manure": FeedstockSpec(
        code="cow_manure",
        ts_pct=0.085,
        vs_of_ts_pct=0.80,
        carbon_kg_per_ton=34.0,
        nitrogen_kg_per_ton=2.00,
        bmp_nm3_per_ton_vs=210.0,
        default_cost_tl_per_ton=175.0,
        cost_min_tl_per_ton=50.0,
        cost_max_tl_per_ton=500.0,
        default_min_tons_day=50.0,
        default_max_tons_day=80.0,
    ),
    "corn_silage": FeedstockSpec(
        code="corn_silage",
        ts_pct=0.320,
        vs_of_ts_pct=0.95,
        carbon_kg_per_ton=144.0,
        nitrogen_kg_per_ton=3.80,
        bmp_nm3_per_ton_vs=340.0,
        default_cost_tl_per_ton=1950.0,
        cost_min_tl_per_ton=800.0,
        cost_max_tl_per_ton=3500.0,
        default_min_tons_day=0.0,
        default_max_tons_day=20.0,
    ),
    "food_waste": FeedstockSpec(
        code="food_waste",
        ts_pct=0.200,
        vs_of_ts_pct=0.90,
        carbon_kg_per_ton=90.0,
        nitrogen_kg_per_ton=5.00,
        bmp_nm3_per_ton_vs=450.0,
        default_cost_tl_per_ton=-75.0,
        cost_min_tl_per_ton=-700.0,
        cost_max_tl_per_ton=900.0,
        default_min_tons_day=0.0,
        default_max_tons_day=15.0,
    ),
    "poultry_manure": FeedstockSpec(
        code="poultry_manure",
        ts_pct=0.260,
        vs_of_ts_pct=0.75,
        carbon_kg_per_ton=88.0,
        nitrogen_kg_per_ton=11.00,
        bmp_nm3_per_ton_vs=260.0,
        default_cost_tl_per_ton=260.0,
        cost_min_tl_per_ton=50.0,
        cost_max_tl_per_ton=700.0,
        default_min_tons_day=0.0,
        default_max_tons_day=12.0,
    ),
    "agri_residue": FeedstockSpec(
        code="agri_residue",
        ts_pct=0.180,
        vs_of_ts_pct=0.88,
        carbon_kg_per_ton=78.0,
        nitrogen_kg_per_ton=1.95,
        bmp_nm3_per_ton_vs=280.0,
        default_cost_tl_per_ton=465.0,
        cost_min_tl_per_ton=150.0,
        cost_max_tl_per_ton=1200.0,
        default_min_tons_day=0.0,
        default_max_tons_day=20.0,
    ),
}

BASELINE_RATION: dict[str, float] = {
    "cow_manure": 64.0,
    "corn_silage": 10.0,
    "food_waste": 10.0,
    "poultry_manure": 4.0,
    "agri_residue": 12.0,
}
