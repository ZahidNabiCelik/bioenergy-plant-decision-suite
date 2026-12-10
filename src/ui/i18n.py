"""Centralized English/Turkish internationalization (i18n) dictionary module.

English (`"en"`) is the default UI language, with single-click switching to
Turkish (`"tr"`). All domain raw codes returned by `src/data/` and `src/models/`
as well as every 3-part card/control tooltip are mapped here so business logic
stays completely decoupled from presentation.
"""

from __future__ import annotations

DEFAULT_LANGUAGE: str = "en"
SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "tr")

INFEASIBILITY_REASON_CODES: tuple[str, ...] = (
    "bounds_conflict",
    "olr_infeasible",
    "dm_infeasible",
    "cn_infeasible",
    "combined_constraints_infeasible",
)

MODULE1_PRESET_CODES: tuple[str, ...] = (
    "standard_operation",
    "high_silage_cost",
    "food_waste_opportunity",
    "cold_reactor_35c",
)

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        # App shell & top navigation bar
        "app.subtitle": "Biogas Feedstock Optimization & Digester Early Warning Platform",
        "app.synthetic_banner": (
            "Transparent Data Disclosure: This demo requires zero physical plant or sensor access. "
            "Historical records (N=730 days) and hourly telemetry streams (168 hours) are deterministically "
            "generated from anaerobic digestion literature ranges (seed=42). Financial KPIs represent gross "
            "feedstock margin before fixed O&M, labor, and depreciation costs."
        ),
        "app.footer": (
            "BioEnergy Plant Decision Suite · Generic 1.5 MWe / 3,000 m³ Mesophilic Reference Plant · "
            "Reference FX (1 EUR ≈ {rate:.2f} TL) · Deterministic Seed = 42"
        ),
        "nav.methodology_btn": "ⓘ Methodology",
        "nav.currency_aria": "Display Currency",
        "nav.lang_aria": "Interface Language",
        "nav.plant_summary_title": "Reference Plant Profile (Generic 1.5 MWe / 3,000 m³ / Max 120 t/day)",
        "nav.mod1_title": "Feedstock Optimizer",
        "nav.mod2_title": "Early Warning & Telemetry",
        # Feedstock labels
        "feedstock.cow_manure": "Cattle Manure",
        "feedstock.corn_silage": "Corn Silage",
        "feedstock.food_waste": "Food & Market Waste",
        "feedstock.poultry_manure": "Poultry Manure",
        "feedstock.agri_residue": "Agricultural Residue",
        # Module 1 - Command strip & presets
        "module1.preset_label": "Scenario Preset",
        "module1.preset.standard_operation": "Standard Operation",
        "module1.preset.high_silage_cost": "High Silage Cost",
        "module1.preset.food_waste_opportunity": "Food Waste Gate-Fee Opportunity",
        "module1.preset.cold_reactor_35c": "Cold Reactor 35°C",
        "module1.pop_prices": "{sym} Prices & Tariff",
        "module1.fx_rate_label": "EUR / TL Reference Rate",
        "module1.fx_equiv_kwh": "≈ {eur}/kWh",
        "module1.fx_equiv_ton": "≈ {eur}/t",
        "module1.pop_bounds": "⚖ Stock Limits",
        "module1.pop_reactor": "🌡 Reactor & Limits",
        "module1.btn_reset": "↺ Reset",
        "module1.btn_apply": "Apply",
        "module1.min_label": "{name} Min (t/d)",
        "module1.max_label": "{name} Max (t/d)",
        "module1.status_optimal": "● Optimal · R² {r2:.2f}",
        "module1.status_infeasible": "▲ Infeasible",
        "module1.controls_operating": "Reactor & Tariff Parameters",
        "module1.controls_prices": "Feedstock Unit Costs (TL / ton)",
        "module1.controls_bounds": "Daily Stock Limits (Min – Max tons/day)",
        "module1.slider_temp": "Target Digester Temperature (°C)",
        "module1.slider_elec_price": "Electricity Feed-in Tariff (TL/kWh)",
        "module1.slider_max_dm": "Max In-Tank Dry Matter Limit (%)",
        "module1.slider_max_olr": "Max OLR Limit (kg VS / m³·day)",
        "module1.gate_fee_hint": (
            "Note: A negative food/market waste cost (e.g., -75 TL/t) models a tipping/gate fee "
            "collected by the plant, directly contributing positive net revenue."
        ),
        "module1.cost_slider_label": "{name} Cost (TL/t)",
        "module1.bound_slider_label": "{name} Stock Range (t/day)",
        # Module 1 - 4 KPI Cards
        "module1.kpi_net_daily_title": "Net Daily Profit ({curr})",
        "module1.suffix_day": "/day",
        "module1.suffix_year": "/yr",
        "module1.kpi_ml_methane": "Daily Methane - ML (Nm³)",
        "module1.kpi_methane_lp_note": "LP: {lp:,.0f} Nm³ ({delta:+.1f}%)",
        "module1.kpi_ml_annual_profit": "Annual Gross Margin Projection ({curr})",
        "module1.kpi_chem_title": "Biochemical Balance",
        "module1.kpi_cn": "C/N",
        "module1.kpi_dm": "DM%",
        "module1.kpi_olr": "OLR",
        "module1.kpi_alpha": "Temp Correction α(T)",
        "module1.kpi_r2": "ML Holdout R²",
        # Module 1 - Side-by-side focus cards
        "module1.card_left_title": "Baseline vs. Optimized Recipe",
        "module1.view_toggle_aria": "Recipe view selector",
        "module1.view_chart": "Chart",
        "module1.view_table": "Recipe Table",
        "module1.card_right_title": "Profitability & Constraints",
        "module1.subtab_waterfall": "Financial Waterfall",
        "module1.subtab_constraints": "Constraint Utilization",
        "module1.subtab_audit": "LP vs. ML Audit",
        "module1.chart_ration_xaxis": "Daily Feed Rate (tons/day)",
        "module1.series_baseline": "Baseline Ration",
        "module1.series_optimized": "Optimized Ration",
        "module1.col_feedstock": "Feedstock",
        "module1.col_base_tons": "Base (t/d)",
        "module1.col_opt_tons": "Opt. (t/d)",
        "module1.col_delta_tons": "Delta (t/d)",
        "module1.col_unit_cost": "Unit ({curr}/t)",
        "module1.col_daily_cost": "Opt. Cost ({curr}/d)",
        "module1.wf_base": "Baseline Margin",
        "module1.wf_elec_delta": "Electricity Uplift",
        "module1.wf_cost_delta": "Feedstock Delta",
        "module1.wf_opt": "Optimized Margin",
        "module1.wf_yaxis": "Daily Gross Margin ({curr}/day)",
        "module1.con_cn": "C/N Ratio (Safe Band: 20 – 30)",
        "module1.con_dm": "In-Tank Dry Matter (DM% ≤ {limit:.1f}%)",
        "module1.con_olr": "Organic Loading Rate (OLR ≤ {limit:.1f})",
        "module1.con_feed": "Total Wet Feed (30 – {limit:.0f} t/day)",
        "module1.con_safe_ok": "✓ Safe Band",
        "module1.table_col_metric": "Audit Metric",
        "module1.table_col_baseline": "Baseline Ration",
        "module1.table_col_optimized": "Optimized Ration",
        "module1.table_col_delta": "Delta",
        "module1.row_lp_methane": "LP Linear Methane (Nm³/day)",
        "module1.row_ml_methane": "ML Digital Twin Methane (Nm³/day)",
        "module1.row_lp_ml_gap": "LP vs. ML Gap (%)",
        "module1.row_elec_kwh": "Electricity Output - ML (kWh/day)",
        "module1.row_ml_profit": "Gross Margin - ML-Audited ({curr}/day)",
        "module1.row_lp_profit": "Gross Margin - LP Linear ({curr}/day)",
        "module1.audit_gap_label": "LP vs. ML Gap",
        "module1.audit_alpha_label": "Temp Factor α(T)",
        "module1.audit_footer": "ML Holdout R² = {r2:.4f} · MAE = {mae:.1f} Nm³/day",
        "module1.alt_ration_chart": "Horizontal grouped bar chart comparing baseline vs optimized feedstock tons per day",
        "module1.alt_ration_table": "Recipe comparison table showing baseline tons, optimized tons, deltas, and daily costs",
        "module1.alt_waterfall_chart": "Financial waterfall chart bridging baseline gross margin to optimized gross margin",
        "module1.alt_audit_table": "Audit table comparing linear LP predictions against the non-linear ML digital twin",
        # Infeasibility messages
        "infeasible.banner_title": "No Feasible Ration Found Under Current Constraints",
        "infeasible.bounds_conflict": (
            "Feedstock min/max bounds or total feed limits (30–120 tons/day) conflict. "
            "Ensure the sum of minimums does not exceed 120 t/day and min ≤ max for each item."
        ),
        "infeasible.olr_infeasible": (
            "Even at minimum allowed feedstock levels, the Organic Loading Rate (OLR) exceeds the ceiling. "
            "Raise the OLR limit or lower minimum bounds on high-VS substrates."
        ),
        "infeasible.dm_infeasible": (
            "Even at minimum allowed feedstock levels, total Dry Matter (%) exceeds the tank limit. "
            "Increase the DM% limit or relax lower bounds on dry substrates."
        ),
        "infeasible.cn_infeasible": (
            "The allowed feedstock bounds cannot achieve a C/N ratio inside the stable [20, 30] window. "
            "Increase upper bounds on carbon-rich (corn silage, agri residue) or nitrogen-balancing feedstocks."
        ),
        "infeasible.combined_constraints_infeasible": (
            "Individual bounds are valid, but the intersection of C/N, DM%, OLR, and stock constraints is empty. "
            "Widen stock ranges or relax DM/OLR ceilings and retry."
        ),
        # Methodology popover
        "methodology.intro": (
            "Module 1 pairs a cross-multiplied linearized `PuLP (CBC)` solver with a non-linear "
            "`GradientBoostingRegressor` digital twin to ensure realistic biological evaluation."
        ),
        "methodology.fx_note": (
            "Currency & Scale Note: All optimizations execute in **Turkish Lira (TL / ₺)**. Approximate EUR (€) "
            "values convert via the **active reference FX rate (`1 EUR = {rate:.2f} TL`)** for scale comparison."
        ),
        "methodology.table_title": "5-Feedstock Literature & Unit Cost Assumptions",
        "methodology.col_code": "Raw Code",
        "methodology.col_name": "Feedstock",
        "methodology.col_dm": "DM (%)",
        "methodology.col_vs_dm": "VS/DM (%)",
        "methodology.col_vs_wet": "Wet VS (%)",
        "methodology.col_cn": "Intrinsic C/N",
        "methodology.col_bmp": "BMP (Nm³/t VS)",
        "methodology.col_ch4_wet": "Wet CH₄ (Nm³/t)",
        "methodology.col_cost_tl": "Default (TL/t)",
        "methodology.col_cost_eur": "Scale (€/t)",
        "methodology.alt_table": "Literature biochemical parameters and December 2026 unit costs for five feedstocks",
        "methodology.energy_summary": (
            "**Energy Assumptions:** $1\\text{{ Nm}}^3\\text{{ CH}}_4 \\approx 9.97\\text{{ kWh}}_{{\\text{{th}}}}$, "
            "CHP efficiency $\\eta_{{\\text{{el}}}} = 39.0\\%$ ($3.8883\\text{{ kWh}}_{{\\text{{el}}}}/\\text{{Nm}}^3$), "
            "default tariff 5.80 TL/kWh (~{eur_kwh:.3f} €/kWh) $\\rightarrow$ **22.5521 TL/Nm³ CH₄**."
        ),
        "methodology.math_summary": (
            "**Linearized Constraints:** "
            "$\\sum (C_i - 20 N_i)x_i \\ge 0$, $\\sum (C_i - 30 N_i)x_i \\le 0$, "
            "$\\sum (\\text{DM}_i - \\text{DM}_{\\max})x_i \\le 0$, "
            "$\\text{OLR} \\le \\text{OLR}_{\\max}$."
        ),
        "methodology.financial_disclaimer": (
            "**Financial Honesty Note:** Reported figures reflect **gross feedstock margin** before fixed O&M, "
            "labor, and CAPEX depreciation. Baseline and optimized rations share the same ML Digital Twin evaluation."
        ),
        # Module 2 - Command strip, banner, sparklines & 4-tab chart
        "module2.scenario_label": "Field Scenario",
        "module2.window_label": "Time Window",
        "module2.window_48": "Last 48h",
        "module2.window_96": "Last 96h",
        "module2.window_168": "All 168h",
        "module2.pop_rules": "ⓘ Cross-Sensor Rules",
        "module2.rules_table_intro": (
            "The hybrid early warning engine pairs an `IsolationForest` trained on 10 normal runs (`1,680 hours`) "
            "with deterministic cross-sensor consistency rules:"
        ),
        "module2.alt_rules_table": "Cross-sensor decision matrix distinguishing acidosis, pH probe drift, and heater failure",
        "module2.lead_time_chip": "First warning: hour {warn} · {lead}h lead time",
        "module2.first_warn_only_chip": "First warning: hour {warn} · No critical alarm",
        "module2.normal_chip": "No alarms in 168h window · ML flags: {cnt}",
        "module2.drift_callout": "Do Not Halt Feeding - pH Probe Calibration Required",
        "module2.primary_action_label": "Primary Action",
        "module2.action_popover_btn": "Operator Action Steps ({count})",
        "module2.action_card_title": "Prioritized Operator Action Steps",
        "module2.sensor_status_ok": "✓ NORMAL",
        "module2.sensor_status_out": "▲ OUT OF BAND",
        "module2.range_temp": "Safe: 37–40 °C",
        "module2.range_ph": "Safe: 6.8–7.4",
        "module2.range_ch4": "Safe: ≥ 53%",
        "module2.range_fostac": "Safe: 0.20–0.40",
        "module2.kpi_temp": "Temperature (°C)",
        "module2.kpi_ph": "pH",
        "module2.kpi_ch4": "Methane (%)",
        "module2.kpi_fostac": "FOS/TAC",
        "module2.chart_card_title": "Diagnostic Telemetry & ML Analytics",
        "module2.subtab_combined": "Combined Telemetry",
        "module2.subtab_evidence": "Acidosis vs. Drift Proof",
        "module2.subtab_thermal_gas": "Thermal & Gas Profile",
        "module2.subtab_ml_score": "ML Anomaly Score",
        "module2.axis_time": "Timestamp",
        "module2.axis_temp": "Temp (°C)",
        "module2.axis_ph": "pH",
        "module2.axis_fostac": "FOS/TAC",
        "module2.axis_ch4": "CH₄ (%)",
        "module2.axis_pressure": "Pressure (mbar)",
        "module2.axis_zscore": "Nominal Deviation (z-score)",
        "module2.axis_score": "Anomaly Score",
        "module2.legend_fostac_roll": "FOS/TAC (12h Avg)",
        "module2.legend_score": "Decision Score",
        "module2.legend_ml_anom": "ML Anomaly",
        "module2.legend_first_warn": "First Warning",
        "module2.legend_first_crit": "First Critical",
        "module2.evidence_col_signal": "Signal",
        "module2.evidence_col_latest": "Latest",
        "module2.evidence_col_trend": "6h Trend",
        "module2.evidence_col_verdict": "Diagnostic Cue",
        "module2.evidence_stable": "Stable",
        "module2.evidence_falling": "Falling",
        "module2.evidence_rising": "Rising",
        "module2.training_badge": "IsolationForest Baseline: 10 deterministic normal runs (1,680 hours)",
        "module2.alt_combined_chart": "Dual-axis combined telemetry chart of pH and FOS/TAC across the selected window",
        "module2.alt_evidence_chart": "Normalized cross-sensor comparison chart separating biological acidosis from pH probe drift",
        "module2.alt_thermal_chart": "Dual-axis chart of digester temperature with mesophilic band and methane percentage",
        "module2.alt_anomaly_chart": "IsolationForest multivariate anomaly decision score timeline",
        # Scenarios
        "scenario.normal_operation": "Normal Stable Operation",
        "scenario.heater_failure": "Heater Failure - Thermal Drop",
        "scenario.acidosis_onset": "Organic Overloading - Acidosis Onset",
        "scenario.ph_sensor_drift": "Sensor Drift - Isolated pH Calibration Drift",
        # Risk levels
        "risk.normal": "NORMAL",
        "risk.warning": "WARNING",
        "risk.critical": "CRITICAL",
        # Diagnoses
        "diagnosis.normal_operation.title": "Healthy Mesophilic Regime",
        "diagnosis.normal_operation.desc": "Temperature, pH, FOS/TAC, and CH₄% remain inside stable operating bounds.",
        "diagnosis.acidosis_onset.title": "Biochemical Acidosis Onset Detected",
        "diagnosis.acidosis_onset.desc": "Rising FOS/TAC and falling CH₄% followed by pH drop confirm volatile fatty acid (VFA) accumulation.",
        "diagnosis.ph_sensor_drift.title": "Isolated pH Probe Drift (Not Biological Acidosis)",
        "diagnosis.ph_sensor_drift.desc": "pH reading drifted downward while FOS/TAC and CH₄% stayed completely stable. Digester biology is healthy; calibrate probe.",
        "diagnosis.heater_failure.title": "Thermal Regime Loss / Heater Failure",
        "diagnosis.heater_failure.desc": "Digester temperature fell below the mesophilic floor (37 °C), suppressing methanogenic activity.",
        "diagnosis.unclassified_anomaly.title": "Unclassified Multivariate Deviation",
        "diagnosis.unclassified_anomaly.desc": "IsolationForest detected a sustained multivariate excursion outside single-fault signatures; manual inspection advised.",
        # Operator Action Codes
        "action.reduce_feeding_rate_30pct": "Immediately reduce daily wet feedstock rate by 30%.",
        "action.pause_high_acid_feedstocks": "Temporarily pause food/market waste and rapidly acidifying substrates.",
        "action.add_alkalinity_buffer": "Dose sodium bicarbonate or increase cattle manure share to restore alkalinity buffer.",
        "action.verify_fos_tac_lab_sample": "Confirm VFA buildup via manual laboratory FOS/TAC titration.",
        "action.do_not_halt_feeding": "DO NOT HALT FEEDING - stable FOS/TAC and CH₄% rule out biological acidosis.",
        "action.calibrate_ph_probe": "Recalibrate the inline pH probe using pH 4.0 / 7.0 buffer standards.",
        "action.inspect_probe_biofouling": "Inspect probe tip for biofouling and check transmitter wiring/signal continuity.",
        "action.cross_check_handheld_ph": "Cross-check digester sample with a calibrated handheld pH meter.",
        "action.inspect_chp_heat_exchanger": "Inspect CHP heat exchanger plates and hot-water mixing valve positions.",
        "action.check_circulation_pumps": "Verify heating-loop circulation pump flow rate and check for cavitation.",
        "action.activate_backup_boiler": "Engage backup heating boiler before digester temperature drops below 36 °C.",
        "action.reduce_olr_during_thermal_recovery": "Lower OLR by 20% until mesophilic thermal stability is restored.",
        "action.maintain_current_ration": "Maintain the current feeding recipe and hydraulic retention time.",
        "action.continue_routine_monitoring": "Continue routine shift sensor and gas-holder monitoring.",
        "action.inspect_scada_telemetry": "Review raw SCADA sensor trends and gas pressure relief lines.",
        "action.perform_manual_lab_check": "Run manual grab-sample checks for pH, dry matter, and FOS/TAC.",
        # Comprehensive 3-part Tooltips (Definition + Calculation + Reference Range)
        "tooltip.nav_methodology": (
            "Opens the model assumptions, synthetic data notice, and unit cost reference table. "
            "Built from literature feedstock properties and the Dec 2026 scale (1 EUR = 55.50 TL). "
            "Use it to verify how every financial and biological number is derived."
        ),
        "tooltip.nav_currency": (
            "Switches all displayed financial KPIs, charts, and tables between Turkish Lira and Euro. "
            "Keeps the LP and ML optimization strictly in TL while converting display outputs via the active EUR/TL rate. "
            "Default is ₺ (TL); switch to € (EUR) at any time."
        ),
        "tooltip.nav_language": (
            "Switches the entire dashboard between English and Turkish without retraining models. "
            "Reads translated labels from a central dictionary while keeping cached ML objects active. "
            "Default is EN; click TR at any time."
        ),
        "tooltip.m1_preset": (
            "Loads a ready-made operating scenario so you can test market or thermal shocks in one click. "
            "Updates unit costs, stock limits, and reactor targets simultaneously before solving. "
            "Default is Standard Operation at 38.5 °C."
        ),
        "tooltip.m1_pop_prices": (
            "Lets you adjust feedstock purchase prices, electricity sales tariff, and the EUR/TL reference rate. "
            "Optimizer maximizes electricity revenue minus net feedstock cost in TL/day. "
            "Negative food-waste cost (-75 TL/t default) models a paid tipping/gate fee."
        ),
        "tooltip.m1_fx_rate": (
            "Exchange rate used to convert TL-denominated financials into EUR across the UI. "
            "Divides every TL figure by this EUR/TL rate for cards, tables, waterfall, and methodology. "
            "Default is 55.50 TL/EUR (Dec 2026 scale); adjustable from 20.00 to 150.00."
        ),
        "tooltip.m1_pop_bounds": (
            "Sets minimum and maximum daily delivery limits for each of the 5 feedstocks. "
            "Enforces supply contracts and storage capacity inside the LP solver. "
            "Total plant wet feed must stay between 30 and 120 tons/day."
        ),
        "tooltip.m1_pop_reactor": (
            "Sets target reactor temperature and physical safety ceilings for the digester blend. "
            "Applies ML temperature correction α(T) and linearized DM% and OLR limits. "
            "Safe mesophilic targets are 37–40 °C, DM ≤ 14%, and OLR ≤ 4.5."
        ),
        "tooltip.m1_reset": (
            "Restores all prices, stock limits, and reactor parameters back to baseline defaults. "
            "Resets widget state to Standard Operation and re-runs the solver immediately. "
            "Useful after testing extreme or infeasible stress cases."
        ),
        "tooltip.m1_btn_apply": (
            "Applies the edited parameters inside this panel and re-solves the optimizer. "
            "Saves all form changes into state before running PuLP and the ML digital twin. "
            "Adjust multiple sliders freely, then click once to update KPIs."
        ),
        "tooltip.m1_slider_elec": (
            "The selling price received per kilowatt-hour of CHP electricity exported to the grid. "
            "Multiplied by daily kWh generated (capped at 36,000 kWh/day) to compute gross revenue. "
            "Adjustable from 3.50 to 9.00 TL/kWh; default is 5.80 TL/kWh."
        ),
        "tooltip.m1_slider_cost": (
            "Net gate cost paid (or fee earned if negative) per wet ton of this feedstock. "
            "Multiplied by daily optimized tons and summed across all 5 substrates. "
            "Food waste allows negative values (-700 to +900 TL/t) for gate-fee contracts."
        ),
        "tooltip.m1_slider_bounds": (
            "Allowed daily feeding range (minimum to maximum wet tons per day) for this substrate. "
            "Constrains the LP decision variable directly within [min, max]. "
            "Must leave enough overlap for total feed to stay within 30–120 t/day."
        ),
        "tooltip.m1_slider_temp": (
            "Operating temperature maintained inside the mesophilic anaerobic digester. "
            "Drives the ML temperature correction factor α(T) relative to the 38.5 °C optimum. "
            "Ideal mesophilic stability lies between 37.0 °C and 40.0 °C."
        ),
        "tooltip.m1_slider_dm": (
            "Maximum allowed solid dry matter share in the combined daily feed blend. "
            "Enforced linearly as sum((DM_i - DM_max) * x_i) <= 0 to prevent pump clogging. "
            "Typical wet-digestion limits sit between 12% and 15% (default 14.0%)."
        ),
        "tooltip.m1_slider_olr": (
            "Maximum daily volatile solids fed per cubic meter of active reactor volume. "
            "Calculated as total wet VS (kg/day) divided by 3,000 m³ reactor volume. "
            "Values above 4.5 kg VS/(m³·day) increase volatile fatty acid acidosis risk."
        ),
        "tooltip.m1_view_toggle": (
            "Switches the recipe card between visual bar comparison and exact numerical breakdown. "
            "Displays the same optimal LP solution in either grouped bars or tabular costs. "
            "Use Recipe Table when inspecting exact tons and daily TL spend."
        ),
        "tooltip.m1_kpi_daily_profit": (
            "Daily cash surplus left from electricity sales after paying net feedstock costs. "
            "Computed as ML-audited electricity revenue minus net feedstock cost and converted via the active currency toggle. "
            "Positive ▲ uplift % shows direct improvement over the 100 t/day baseline ration."
        ),
        "tooltip.m1_kpi_methane": (
            "Realistic daily biomethane volume predicted by the non-linear ML Digital Twin. "
            "Estimated by GradientBoostingRegressor using ration tons, temperature, C/N, DM%, and OLR. "
            "Compare against the LP line underneath to see how non-linear biology adjusts linear yields."
        ),
        "tooltip.m1_kpi_annual_profit": (
            "Projected yearly gross feedstock margin if the daily recipe holds steady all year. "
            "Calculated by multiplying the ML-audited daily gross margin by 365 days in the selected display currency. "
            "Excludes fixed plant O&M, staffing, and depreciation; reciprocal currency uses the active EUR/TL rate."
        ),
        "tooltip.m1_kpi_biochem": (
            "Summary of the three core chemical balance indicators for reactor health. "
            "Computed across the full mix via total C/N ratio, weighted DM%, and OLR over 3,000 m³. "
            "Healthy limits are C/N 20–30, DM ≤ 14%, and OLR ≤ 4.5 kg VS/(m³·day)."
        ),
        "tooltip.m1_card_recipe": (
            "Shows how many wet tons of each feedstock to feed daily compared to the baseline mix. "
            "Solved by PuLP (CBC) linear programming under all biological and stock constraints. "
            "Blue/petrol bars above gray indicate substrates increased for higher net margin."
        ),
        "tooltip.m1_card_profit_constraints": (
            "Explains where extra profit comes from and how close the mix runs to safety limits. "
            "Combines a margin waterfall, constraint utilization bars, and an LP-vs-ML audit table. "
            "Constraints below 100% and inside green bands indicate safe operating headroom."
        ),
        "tooltip.m1_lp_ml_gap": (
            "Percentage difference between the non-linear ML yield estimate and the linear LP yield. "
            "Calculated as (ML_methane - LP_methane) / LP_methane × 100%. "
            "Small gaps (within ±5%) confirm the linear optimizer aligns well with biological reality."
        ),
        "tooltip.m1_temp_alpha": (
            "Dimensionless methane yield multiplier adjusting for deviations from 38.5 °C. "
            "Calculated as the ratio of ML-predicted yield at target T to yield at 38.5 °C, clipped to [0.50, 1.10]. "
            "A value of 1.000 means optimal thermal efficiency; below 0.90 indicates thermal loss."
        ),
        "tooltip.m2_scenario": (
            "Selects one of four 168-hour synthetic SCADA telemetry streams to test fault detection. "
            "Generated deterministically with realistic diurnal cycles and staggered fault cascades. "
            "Compare acidosis_onset against ph_sensor_drift to see false-alarm suppression."
        ),
        "tooltip.m2_window": (
            "Controls how many trailing hours are shown in the sparklines and diagnostic charts. "
            "Slices the full 168-hour run to the last 48h, 96h, or all 168h without altering scoring. "
            "Use 48h to zoom in on late-stage escalation or 168h for full baseline context."
        ),
        "tooltip.m2_rules_pop": (
            "Displays the cross-sensor logic separating true biological faults from sensor drift. "
            "Combines IsolationForest multivariate scores with directional pH, FOS/TAC, CH₄%, and T rules. "
            "Prevents halting feed when only the pH probe drifts."
        ),
        "tooltip.m2_status_banner": (
            "Overall digester health status, root-cause diagnosis, and warning lead time. "
            "Derived from the latest cross-sensor rule state and trailing 6-hour IsolationForest anomaly rate. "
            "NORMAL (green) = healthy; WARNING (amber) = inspect/calibrate; CRITICAL (red) = urgent feed/heat action."
        ),
        "tooltip.m2_actions_pop": (
            "Lists prioritized operator steps matched strictly to the diagnosed root cause. "
            "Mapped deterministically from raw diagnosis codes to prevent alarm fatigue. "
            "Follow steps in numerical order; drift faults advise calibrating rather than stopping feed."
        ),
        "tooltip.m2_sensor_temp": (
            "Reactor core temperature showing whether heating keeps microbes active. "
            "Displays the latest hourly reading, 6-hour change, and trend sparkline with green target band. "
            "Ideal mesophilic band is 37.0–40.0 °C; below 35.5 °C triggers critical heater failure."
        ),
        "tooltip.m2_sensor_ph": (
            "Acidity/alkalinity reading of the digester slurry measured by the inline probe. "
            "Shows latest pH, 6-hour delta, and sparkline relative to the healthy shaded range. "
            "Target range is 6.8–7.4; a drop alone without rising FOS/TAC indicates probe drift."
        ),
        "tooltip.m2_sensor_ch4": (
            "Share of methane gas in raw biogas, reflecting methanogen energy conversion health. "
            "Displays latest percentage, 6-hour shift, and trend sparkline against the 53% floor. "
            "Healthy steady biogas runs at 54–59%; drops below 51% signal severe inhibition."
        ),
        "tooltip.m2_sensor_fostac": (
            "Early-warning ratio comparing volatile fatty acids (FOS) to alkalinity buffer (TAC). "
            "Tracked hourly with a 12-hour rolling average to smooth short-term feeding noise. "
            "Stable range is 0.20–0.40; values ≥ 0.40 warn of overloading and ≥ 0.50 indicate acidosis."
        ),
        "tooltip.m2_chart_card": (
            "Interactive diagnostic workspace combining sensor trends, cross-sensor proof, and ML scores. "
            "Plots dual-axis telemetry, z-score deviations, thermal/gas profiles, and IsolationForest scores. "
            "Dashed vertical lines mark the exact hour warning and critical thresholds were crossed."
        ),
    },
    "tr": {
        # App shell & top navigation bar
        "app.subtitle": "Biyogaz Tesisi Rasyon Optimizasyonu ve Erken Uyarı Platformu",
        "app.synthetic_banner": (
            "Şeffaf Veri Beyanı: Bu demo fiziksel sensör veya tesis erişimi gerektirmez. "
            "Tarihsel veriler (N=730 gün) ve saatlik telemetri akışları (168 saat) literatür aralıklarından "
            "deterministik olarak (seed=42) üretilmiştir. Finansal KPI'lar sabit işletme giderleri (O&M, "
            "personel, amortisman) öncesi brüt hammadde kâr marjını gösterir."
        ),
        "app.footer": (
            "BioEnergy Plant Decision Suite · Jenerik 1,5 MWe / 3.000 m³ Mezofilik Referans Tesis · "
            "Referans Kur (1 EUR ≈ {rate:.2f} TL) · Deterministik Seed = 42"
        ),
        "nav.methodology_btn": "ⓘ Metodoloji",
        "nav.currency_aria": "Gösterim Para Birimi",
        "nav.lang_aria": "Arayüz Dili",
        "nav.plant_summary_title": "Referans Tesis Profili (Jenerik 1,5 MWe / 3.000 m³ / Maks. 120 t/gün)",
        "nav.mod1_title": "Rasyon Optimizatörü",
        "nav.mod2_title": "Erken Uyarı & Telemetri",
        # Feedstock labels
        "feedstock.cow_manure": "İnek Gübresi",
        "feedstock.corn_silage": "Mısır Silajı",
        "feedstock.food_waste": "Gıda / Hal Atığı",
        "feedstock.poultry_manure": "Tavuk Gübresi",
        "feedstock.agri_residue": "Bitkisel / Tarımsal Posa",
        # Module 1 - Command strip & presets
        "module1.preset_label": "Senaryo Ön Ayarı",
        "module1.preset.standard_operation": "Standart İşletme",
        "module1.preset.high_silage_cost": "Yüksek Silaj Maliyeti",
        "module1.preset.food_waste_opportunity": "Gıda Atığı Kabul Fırsatı",
        "module1.preset.cold_reactor_35c": "Soğuk Reaktör 35°C",
        "module1.pop_prices": "{sym} Fiyat & Tarife",
        "module1.fx_rate_label": "EUR / TL Referans Kuru",
        "module1.fx_equiv_kwh": "≈ {eur}/kWh",
        "module1.fx_equiv_ton": "≈ {eur}/t",
        "module1.pop_bounds": "⚖ Stok Limitleri",
        "module1.pop_reactor": "🌡 Reaktör & Kısıtlar",
        "module1.btn_reset": "↺ Sıfırla",
        "module1.btn_apply": "Uygula",
        "module1.min_label": "{name} Min (t/g)",
        "module1.max_label": "{name} Maks (t/g)",
        "module1.status_optimal": "● Optimal · R² {r2:.2f}",
        "module1.status_infeasible": "▲ Fizibilite Dışı",
        "module1.controls_operating": "Reaktör ve Tarife Parametreleri",
        "module1.controls_prices": "Hammadde Birim Maliyetleri (₺ / ton)",
        "module1.controls_bounds": "Günlük Stok Sınırları (Min – Maks ton/gün)",
        "module1.slider_temp": "Hedef Reaktör Sıcaklığı (°C)",
        "module1.slider_elec_price": "Elektrik Satış Tarifesi (₺/kWh)",
        "module1.slider_max_dm": "Maksimum Tank İçi Kuru Madde Limiti (%)",
        "module1.slider_max_olr": "Maksimum OLR Limiti (kg OKM / m³·gün)",
        "module1.gate_fee_hint": (
            "Not: Gıda / hal atığında negatif maliyet (örn. -75 ₺/t), tesisin atık kabul ücreti "
            "(gate fee) tahsil ettiğini ve net gelire doğrudan katkı sağladığını ifade eder."
        ),
        "module1.cost_slider_label": "{name} Maliyeti (₺/t)",
        "module1.bound_slider_label": "{name} Stok Aralığı (t/gün)",
        # Module 1 - 4 KPI Cards
        "module1.kpi_net_daily_title": "Net Günlük Kâr ({curr})",
        "module1.suffix_day": "/gün",
        "module1.suffix_year": "/yıl",
        "module1.kpi_ml_methane": "Günlük Metan - ML (Nm³)",
        "module1.kpi_methane_lp_note": "LP: {lp:,.0f} Nm³ ({delta:+.1f}%)",
        "module1.kpi_ml_annual_profit": "Yıllık Brüt Marj Projeksiyonu ({curr})",
        "module1.kpi_chem_title": "Biyokimyasal Denge",
        "module1.kpi_cn": "C/N",
        "module1.kpi_dm": "KM%",
        "module1.kpi_olr": "OLR",
        "module1.kpi_alpha": "Sıcaklık Düzeltme α(T)",
        "module1.kpi_r2": "ML Test R²",
        # Module 1 - Side-by-side focus cards
        "module1.card_left_title": "Baz vs. Optimize Reçete",
        "module1.view_toggle_aria": "Reçete görünüm seçimi",
        "module1.view_chart": "Grafik",
        "module1.view_table": "Reçete Tablosu",
        "module1.card_right_title": "Kârlılık & Kısıt Dengesi",
        "module1.subtab_waterfall": "Finansal Şelale",
        "module1.subtab_constraints": "Kısıt Kullanımı",
        "module1.subtab_audit": "LP vs. ML Denetimi",
        "module1.chart_ration_xaxis": "Günlük Miktar (ton/gün)",
        "module1.series_baseline": "Baz Rasyon",
        "module1.series_optimized": "Optimize Rasyon",
        "module1.col_feedstock": "Hammadde",
        "module1.col_base_tons": "Baz (t/g)",
        "module1.col_opt_tons": "Optimize (t/g)",
        "module1.col_delta_tons": "Fark (t/g)",
        "module1.col_unit_cost": "Birim ({curr}/t)",
        "module1.col_daily_cost": "Opt. Tutar ({curr}/g)",
        "module1.wf_base": "Baz Marj",
        "module1.wf_elec_delta": "Ek Elektrik Geliri",
        "module1.wf_cost_delta": "Hammadde Farkı",
        "module1.wf_opt": "Optimize Marj",
        "module1.wf_yaxis": "Günlük Brüt Marj ({curr}/gün)",
        "module1.con_cn": "C/N Oranı (Güvenli Bölge: 20 – 30)",
        "module1.con_dm": "Tank Kuru Madde (KM% ≤ %{limit:.1f})",
        "module1.con_olr": "Organik Yükleme Hızı (OLR ≤ {limit:.1f})",
        "module1.con_feed": "Toplam Yaş Besleme (30 – {limit:.0f} t/gün)",
        "module1.con_safe_ok": "✓ Güvenli Bant",
        "module1.table_col_metric": "Denetim Metriği",
        "module1.table_col_baseline": "Baz Rasyon",
        "module1.table_col_optimized": "Optimize Rasyon",
        "module1.table_col_delta": "Fark",
        "module1.row_lp_methane": "LP Doğrusal Metan (Nm³/gün)",
        "module1.row_ml_methane": "ML Dijital İkiz Metan (Nm³/gün)",
        "module1.row_lp_ml_gap": "LP vs. ML Sapması (%)",
        "module1.row_elec_kwh": "Elektrik Üretimi - ML (kWh/gün)",
        "module1.row_ml_profit": "Brüt Marj - ML Bazlı ({curr}/gün)",
        "module1.row_lp_profit": "Brüt Marj - LP Doğrusal ({curr}/gün)",
        "module1.audit_gap_label": "LP vs. ML Sapması",
        "module1.audit_alpha_label": "Sıcaklık Katsayısı α(T)",
        "module1.audit_footer": "ML Holdout R² = {r2:.4f} · MAE = {mae:.1f} Nm³/gün",
        "module1.alt_ration_chart": "Baz ve optimize günlük hammadde reçetesini ton/gün cinsinden karşılaştıran yatay çubuk grafik",
        "module1.alt_ration_table": "Baz ve optimize rasyon miktarları ile birim ve günlük maliyet tablosu",
        "module1.alt_waterfall_chart": "Baz marjdan optimize marja geçişi gösteren finansal şelale grafiği",
        "module1.alt_audit_table": "Doğrusal LP modeli ile ML Dijital İkiz tahminlerini karşılaştıran denetim tablosu",
        # Infeasibility messages
        "infeasible.banner_title": "Seçilen Kısıtlar Altında Fizibil Rasyon Bulunamadı",
        "infeasible.bounds_conflict": (
            "Alt ve üst stok sınırları veya toplam besleme aralığı (30–120 ton/gün) çelişiyor. "
            "Minimumların toplamının 120 tonu aşmadığından ve her hammadde için min ≤ maks olduğundan emin olun."
        ),
        "infeasible.olr_infeasible": (
            "Mevcut minimum stoklarla dahi Organik Yükleme Hızı (OLR) belirlenen tavanı aşıyor. "
            "OLR limitini yükseltin veya yüksek OKM'li hammaddelerin minimum stok zorunluluğunu azaltın."
        ),
        "infeasible.dm_infeasible": (
            "Mevcut minimum stoklarla tank içi toplam Kuru Madde (%) sınırı aşılmaktadır. "
            "KM limitini yükseltin veya yüksek kuru maddeli silaj/tavuk gübresi alt sınırını düşürün."
        ),
        "infeasible.cn_infeasible": (
            "İzin verilen hammadde aralığı ile C/N oranı [20, 30] kararlı bölgesine getirilemiyor. "
            "Yüksek karbonlu (mısır silajı, tarımsal posa) veya azot dengeleyici kaynakların üst sınırını artırın."
        ),
        "infeasible.combined_constraints_infeasible": (
            "Tekil kısıtlar uyumlu görünse de C/N, KM%, OLR ve stok sınırlarının kesişimi boş küme oluşturuyor. "
            "Stok aralıklarını genişleterek veya KM/OLR limitlerini gevşeterek tekrar deneyin."
        ),
        # Methodology popover
        "methodology.intro": (
            "Modül 1, kararlı reaktör kimyasını korumak için çapraz çarpımla doğrusallaştırılmış `PuLP (CBC)` "
            "optimizasyonunu `GradientBoostingRegressor` tabanlı doğrusal olmayan dijital ikiz ile birleştirir."
        ),
        "methodology.fx_note": (
            "Para Birimi ve Ölçek Notu: Tüm hesaplamalar **TL (₺)** üzerinden yürütülür. Yaklaşık EUR (€) "
            "değerleri **aktif referans kur (`1 EUR = {rate:.2f} TL`)** üzerinden ölçek karşılaştırması içindir."
        ),
        "methodology.table_title": "5 Hammadde Literatür ve Birim Maliyet Tablosu",
        "methodology.col_code": "Ham Kod",
        "methodology.col_name": "Hammadde",
        "methodology.col_dm": "KM (%)",
        "methodology.col_vs_dm": "OKM/KM (%)",
        "methodology.col_vs_wet": "Yaş OKM (%)",
        "methodology.col_cn": "İçsel C/N",
        "methodology.col_bmp": "BMP (Nm³/t OKM)",
        "methodology.col_ch4_wet": "Yaş CH₄ (Nm³/t)",
        "methodology.col_cost_tl": "Varsayılan (₺/t)",
        "methodology.col_cost_eur": "Ölçek (€/t)",
        "methodology.alt_table": "Beş biyokütle hammaddesi için literatür parametreleri ve Aralık 2026 birim maliyet tablosu",
        "methodology.energy_summary": (
            "**Enerji Varsayımları:** $1\\text{{ Nm}}^3\\text{{ CH}}_4 \\approx 9{{,}}97\\text{{ kWh}}_{{\\text{{th}}}}$, "
            "CHP verimi $\\eta_{{\\text{{el}}}} = \\%39{{,}}0$ ($3{{,}}8883\\text{{ kWh}}_{{\\text{{el}}}}/\\text{{Nm}}^3$), "
            "varsayılan tarife 5,80 ₺/kWh (~{eur_kwh:.3f} €/kWh) $\\rightarrow$ **22,5521 ₺/Nm³ CH₄**."
        ),
        "methodology.math_summary": (
            "**Doğrusallaştırılmış Kısıtlar:** "
            "$\\sum (C_i - 20 N_i)x_i \\ge 0$, $\\sum (C_i - 30 N_i)x_i \\le 0$, "
            "$\\sum (\\text{KM}_i - \\text{KM}_{\\max})x_i \\le 0$, "
            "$\\text{OLR} \\le \\text{OLR}_{\\max}$."
        ),
        "methodology.financial_disclaimer": (
            "**Finansal Dürüstlük Notu:** Raporlanan kârlar bakım-onarım (O&M), işçilik ve amortisman öncesi "
            "**brüt hammadde kâr marjıdır**. Baz ve optimize rasyon her iki tarafta da ML Dijital İkiz ile kıyaslanır."
        ),
        # Module 2 - Command strip, banner, sparklines & 4-tab chart
        "module2.scenario_label": "Saha Senaryosu",
        "module2.window_label": "Zaman Penceresi",
        "module2.window_48": "Son 48 Saat",
        "module2.window_96": "Son 96 Saat",
        "module2.window_168": "Tüm 168 Saat",
        "module2.pop_rules": "ⓘ Çapraz Sensör Kuralları",
        "module2.rules_table_intro": (
            "Hibrit erken uyarı motoru 10 normal çalıştırma (`1.680 saat`) üzerinde eğitilmiş "
            "`IsolationForest` skorunu aşağıdaki fiziksel çapraz sensör karar kurallarıyla birleştirir:"
        ),
        "module2.alt_rules_table": "Asidoz, pH sensör sapması ve ısıtıcı arızasını ayıran çapraz sensör karar matrisi",
        "module2.lead_time_chip": "İlk uyarı: {warn}. saat · {lead} saat öncü süre",
        "module2.first_warn_only_chip": "İlk uyarı: {warn}. saat · Kritik alarm yok",
        "module2.normal_chip": "168 saatlik pencerede alarm yok · ML sapma: {cnt}",
        "module2.drift_callout": "Beslemeyi Kesme - pH Probu Kalibrasyonu Gerekli",
        "module2.primary_action_label": "Öncelikli Eylem",
        "module2.action_popover_btn": "Operatör Eylem Adımları ({count})",
        "module2.action_card_title": "Öncelikli Operatör Eylem Adımları",
        "module2.sensor_status_ok": "✓ NORMAL",
        "module2.sensor_status_out": "▲ EŞİK DIŞI",
        "module2.range_temp": "Hedef: 37–40 °C",
        "module2.range_ph": "Hedef: 6,8–7,4",
        "module2.range_ch4": "Hedef: ≥ %53",
        "module2.range_fostac": "Hedef: 0,20–0,40",
        "module2.kpi_temp": "Sıcaklık (°C)",
        "module2.kpi_ph": "pH",
        "module2.kpi_ch4": "Metan (%)",
        "module2.kpi_fostac": "FOS/TAC",
        "module2.chart_card_title": "Tanısal Telemetri ve ML Analitiği",
        "module2.subtab_combined": "Birleşik Telemetri",
        "module2.subtab_evidence": "Asidoz vs. Drift Kanıtı",
        "module2.subtab_thermal_gas": "Isı & Gaz Profili",
        "module2.subtab_ml_score": "ML Anomali Skoru",
        "module2.axis_time": "Zaman",
        "module2.axis_temp": "Sıcaklık (°C)",
        "module2.axis_ph": "pH",
        "module2.axis_fostac": "FOS/TAC",
        "module2.axis_ch4": "CH₄ (%)",
        "module2.axis_pressure": "Basınç (mbar)",
        "module2.axis_zscore": "Nominal Sapma (z-skoru)",
        "module2.axis_score": "Anomali Skoru",
        "module2.legend_fostac_roll": "FOS/TAC (12s Ort.)",
        "module2.legend_score": "Karar Skoru",
        "module2.legend_ml_anom": "ML Anomalisi",
        "module2.legend_first_warn": "İlk Uyarı",
        "module2.legend_first_crit": "İlk Kritik",
        "module2.evidence_col_signal": "Gösterge",
        "module2.evidence_col_latest": "Son Değer",
        "module2.evidence_col_trend": "6s Eğilim",
        "module2.evidence_col_verdict": "Kanıt Yorumu",
        "module2.evidence_stable": "Stabil",
        "module2.evidence_falling": "Düşüyor",
        "module2.evidence_rising": "Yükseliyor",
        "module2.training_badge": "IsolationForest Eğitim Tabanı: 10 deterministik normal çalıştırma (1.680 saat)",
        "module2.alt_combined_chart": "Seçili zaman penceresinde pH ve FOS/TAC ikili eksen birleşik telemetri grafiği",
        "module2.alt_evidence_chart": "pH, FOS/TAC ve CH4% sapmalarını karşılaştıran asidoz ve sensör drift ayrım grafiği",
        "module2.alt_thermal_chart": "Reaktör sıcaklığı ve metan yüzdesini mezofilik bantla gösteren grafik",
        "module2.alt_anomaly_chart": "IsolationForest çok değişkenli anomali skoru zaman çizelgesi",
        # Scenarios
        "scenario.normal_operation": "Normal Stabil Çalışma",
        "scenario.heater_failure": "Isıtıcı Arızası - Sıcaklık Düşüşü",
        "scenario.acidosis_onset": "Aşırı Organik Yükleme - Asidoz Başlangıcı",
        "scenario.ph_sensor_drift": "Sensör Sapması - İzole pH Drift",
        # Risk levels
        "risk.normal": "NORMAL",
        "risk.warning": "UYARI",
        "risk.critical": "KRİTİK",
        # Diagnoses
        "diagnosis.normal_operation.title": "Sağlıklı Mezofilik Rejim",
        "diagnosis.normal_operation.desc": "Sıcaklık, pH, FOS/TAC ve CH₄% parametreleri kararlı işletme bandında seyrediyor.",
        "diagnosis.acidosis_onset.title": "Biyokimyasal Asidoz Başlangıcı Tespit Edildi",
        "diagnosis.acidosis_onset.desc": "FOS/TAC artışı ve CH₄% düşüşünü pH çöküşü izliyor; uçucu yağ asidi (VFA) birikimi doğrulanıyor.",
        "diagnosis.ph_sensor_drift.title": "İzole pH Sensör Sapması (Biyolojik Asidoz Değil)",
        "diagnosis.ph_sensor_drift.desc": "pH okuması düşerken FOS/TAC ve CH₄% tamamen stabil. Reaktör biyolojisi sağlıklı; prob kalibrasyonu gerekli.",
        "diagnosis.heater_failure.title": "Termal Rejim Kaybı / Isıtıcı Arızası",
        "diagnosis.heater_failure.desc": "Reaktör sıcaklığı mezofilik alt sınırın (37 °C) altına gerileyerek metan aktivitesini yavaşlatıyor.",
        "diagnosis.unclassified_anomaly.title": "Sınıflandırılmamış Çok Değişkenli Sapma",
        "diagnosis.unclassified_anomaly.desc": "IsolationForest sürdürülebilir çok boyutlu sapma yakaladı; tekil arıza imzası dışında manuel kontrol önerilir.",
        # Operator Action Codes
        "action.reduce_feeding_rate_30pct": "Günlük yaş besleme debisini acilen %30 azaltın.",
        "action.pause_high_acid_feedstocks": "Gıda / hal atığı ve yüksek hızlı asit üreten beslemeleri geçici olarak durdurun.",
        "action.add_alkalinity_buffer": "Tampon kapasitesini korumak için sodyum bikarbonat veya inek gübresi oranını artırın.",
        "action.verify_fos_tac_lab_sample": "Laboratuvarda manuel FOS/TAC titrasyonu ile VFA birikimini doğrulayın.",
        "action.do_not_halt_feeding": "BESLEMEYİ KESMEYİN - FOS/TAC ve CH₄% stabil olduğu için biyolojik asidoz yoktur.",
        "action.calibrate_ph_probe": "Online pH probunu pH 4,0 / 7,0 tampon çözeltileriyle yeniden kalibre edin.",
        "action.inspect_probe_biofouling": "Prob ucunda biyofilm kirlenmesi veya kablo/transmitter temassızlığı kontrolü yapın.",
        "action.cross_check_handheld_ph": "Numune vanasından el tipi kalibreli pH metre ile çapraz ölçüm alın.",
        "action.inspect_chp_heat_exchanger": "CHP ısı eşanjörü plakalarını ve sıcak su vana konumlarını kontrol edin.",
        "action.check_circulation_pumps": "Reaktör ısıtma sirkülasyon pompalarının debi ve kavitasyon durumunu inceleyin.",
        "action.activate_backup_boiler": "Sıcaklık 36 °C altına inmeden yedek kazanı devreye alın.",
        "action.reduce_olr_during_thermal_recovery": "Termal toparlanma tamamlanana kadar OLR yükünü %20 düşürün.",
        "action.maintain_current_ration": "Mevcut besleme reçetesini ve hidrolik bekleme süresini koruyun.",
        "action.continue_routine_monitoring": "Rutin vardiya başı sensör ve gazometre izlemesine devam edin.",
        "action.inspect_scada_telemetry": "SCADA ham sensör trendlerini ve basınç tahliye hatlarını gözden geçirin.",
        "action.perform_manual_lab_check": "Reaktör çıkış numunesinde manuel pH, KM ve FOS/TAC doğrulaması yapın.",
        # Comprehensive 3-part Tooltips (Definition + Calculation + Reference Range)
        "tooltip.nav_methodology": (
            "Model varsayımlarını, sentetik veri beyanını ve birim maliyet tablosunu açar. "
            "Literatür hammadde parametreleri ile Aralık 2026 referans kurunu (1 EUR = 55,50 TL) esas alır. "
            "Tüm finansal ve biyolojik hesapların kaynağını şeffafça doğrulamak için kullanın."
        ),
        "tooltip.nav_currency": (
            "Ekrandaki tüm finansal KPI, grafik ve tabloları Türk Lirası ile Euro arasında anında dönüştürür. "
            "LP ve ML hesaplamalarını TL bazında koruyarak sunum çıktılarını aktif EUR/TL kuruyla böler. "
            "Varsayılan değer ₺ (TL)'dir; istediğiniz anda € (EUR) seçebilirsiniz."
        ),
        "tooltip.nav_language": (
            "Modelleri yeniden eğitmeden tüm arayüzü İngilizce ve Türkçe arasında anında değiştirir. "
            "Önbellekteki ML nesnelerini koruyarak etiketleri merkezi sözlükten günceller. "
            "Varsayılan dil EN'dir; istediğiniz anda TR'ye geçebilirsiniz."
        ),
        "tooltip.m1_preset": (
            "Piyasa veya sıcaklık şoklarını tek tıkla test etmek için hazır işletme senaryosu yükler. "
            "Çözüm öncesi birim maliyetleri, stok limitlerini ve reaktör hedeflerini birlikte günceller. "
            "Varsayılan değer 38,5 °C'de Standart İşletme senaryosudur."
        ),
        "tooltip.m1_pop_prices": (
            "Beş hammaddenin alış maliyetini, elektrik satış tarifesini ve EUR/TL referans kurunu ayarlamanızı sağlar. "
            "Optimizatör günlük elektrik geliri eksi net hammadde maliyetini (₺/gün) maksimize eder. "
            "Gıda atığında negatif değer (-75 ₺/t) tesisin kabul ücreti tahsil etmesini modeller."
        ),
        "tooltip.m1_fx_rate": (
            "TL bazlı finansal çıktıları arayüz genelinde Euro'ya çevirmek için kullanılan referans kurdur. "
            "KPI kartları, tablolar, şelale grafiği ve metodoloji tablosundaki TL tutarlarını bu kura böler. "
            "Varsayılan 55,50 TL/EUR (Aralık 2026 ölçeği); 20,00 ile 150,00 arasında ayarlanabilir."
        ),
        "tooltip.m1_pop_bounds": (
            "Her hammadde için günlük en az ve en fazla besleme sınırlarını belirler. "
            "Tedarik sözleşmelerini ve depo kapasitelerini LP çözücüsü içinde zorunlu tutar. "
            "Toplam tesis yaş beslemesi günlük 30 ile 120 ton arasında kalmalıdır."
        ),
        "tooltip.m1_pop_reactor": (
            "Reaktör hedef sıcaklığını ve karışım için fiziksel güvenlik tavanlarını ayarlar. "
            "ML sıcaklık düzeltme katsayısı α(T) ile doğrusallaştırılmış KM% ve OLR kısıtlarını uygular. "
            "Güvenli mezofilik sınırlar: 37–40 °C, KM ≤ %14 ve OLR ≤ 4,5."
        ),
        "tooltip.m1_reset": (
            "Tüm fiyat, stok ve reaktör parametrelerini başlangıç varsayımlarına döndürür. "
            "Arayüz durumunu Standart İşletme ön ayarına sıfırlayıp çözücüyü anında yeniden çalıştırır. "
            "Uç veya fizibilite dışı senaryoları denedikten sonra hızlı dönüş sağlar."
        ),
        "tooltip.m1_btn_apply": (
            "Bu paneldeki tüm güncellenmiş parametreleri onaylayıp optimizatörü yeniden çalıştırır. "
            "PuLP ve ML dijital ikizi koşmadan önce form değerlerini kalıcı duruma işler. "
            "Birden fazla değeri rahatça ayarlayıp tek tıkla KPI'ları güncelleyin."
        ),
        "tooltip.m1_slider_elec": (
            "CHP ünitesinin şebekeye sattığı her kilovat-saat elektrik için alınan birim fiyattır. "
            "Günlük üretilen elektrikle (maks. 36.000 kWh/gün) çarpılarak brüt geliri oluşturur. "
            "3,50–9,00 ₺/kWh aralığında ayarlanabilir; varsayılan tarife 5,80 ₺/kWh'tir."
        ),
        "tooltip.m1_slider_cost": (
            "Bu hammaddenin yaş tonu başına ödenen net bedel (negatifse elde edilen kabul geliri) tutarıdır. "
            "Günlük optimum tonajla çarpılıp beş hammadde üzerinden toplanır. "
            "Gıda atığı kabul ücreti senaryoları için -700 ile +900 ₺/t aralığını destekler."
        ),
        "tooltip.m1_slider_bounds": (
            "Bu hammadde için günlük izin verilen en düşük ve en yüksek besleme aralığıdır. "
            "LP karar değişkenini doğrudan [min, maks] ton/gün aralığında sınırlar. "
            "Toplam beslemenin 30–120 ton/gün bandında kalmasına izin verecek boşluk bırakmalıdır."
        ),
        "tooltip.m1_slider_temp": (
            "Mezofilik anaerobik reaktör içinde sürdürülen hedef çalışma sıcaklığıdır. "
            "38,5 °C optimumuna göre ML sıcaklık düzeltme katsayısı α(T) değerini belirler. "
            "İdeal mezofilik biyolojik denge aralığı 37,0 °C – 40,0 °C arasındadır."
        ),
        "tooltip.m1_slider_dm": (
            "Günlük beslenen karışımın içerebileceği en yüksek toplam kuru madde oranıdır. "
            "Pompa tıkanmasını önlemek için ∑((KM_i - KM_max)·x_i) ≤ 0 şeklinde doğrusallaştırılır. "
            "Yaş mezofilik çürütme için standart sınır %12–15 (varsayılan %14,0) düzeyindedir."
        ),
        "tooltip.m1_slider_olr": (
            "Aktif reaktör hacminin metreküpü başına günlük verilen organik kuru madde yüküdür. "
            "Toplam yaş OKM (kg/gün) değerinin 3.000 m³ reaktör hacmine bölünmesiyle hesaplanır. "
            "4,5 kg OKM/(m³·gün) üzerindeki değerler asidoz riskini hızla artırır."
        ),
        "tooltip.m1_view_toggle": (
            "Reçete kartını görsel çubuk karşılaştırması ile sayısal maliyet tablosu arasında değiştirir. "
            "Aynı optimum LP reçetesini grafik ya da detaylı tonaj/tutar satırları olarak sunar. "
            "Kesin tonaj ve günlük TL giderini görmek için Reçete Tablosu görünümünü seçin."
        ),
        "tooltip.m1_kpi_daily_profit": (
            "Elektrik satış gelirinden net hammadde maliyeti düşüldükten sonra kalan günlük nakit fazlasıdır. "
            "ML Dijital İkiz elektrik geliri eksi net hammadde maliyetiyle hesaplanır ve seçili para birimine çevrilir. "
            "Pozitif ▲ artış yüzdesi 100 t/gün baz rasyona kıyasla net iyileşmeyi gösterir."
        ),
        "tooltip.m1_kpi_methane": (
            "Doğrusal olmayan ML Dijital İkiz modelinin öngördüğü gerçekçi günlük metan üretimidir. "
            "GradientBoostingRegressor tarafından rasyon, sıcaklık, C/N, KM% ve OLR ile tahmin edilir. "
            "Alt satırdaki LP değeriyle kıyaslayarak biyolojik sapma payını görebilirsiniz."
        ),
        "tooltip.m1_kpi_annual_profit": (
            "Mevcut günlük optimum reçetenin yıl boyu korunması halinde oluşan yıllık brüt marj projeksiyonudur. "
            "ML denetimli günlük brüt marjın 365 günle çarpılıp aktif para birimine çevrilmesiyle hesaplanır. "
            "Sabit O&M, işçilik ve amortismanı içermez; alt rozet aktif EUR/TL kuruyla karşıt tutarı verir."
        ),
        "tooltip.m1_kpi_biochem": (
            "Reaktör kararlılığını belirleyen üç temel biyokimyasal denge göstergesinin özetidir. "
            "Karışım bazında toplam C/N oranı, ağırlıklı KM% ve 3.000 m³ hacim üzerinden OLR ile hesaplanır. "
            "Sağlıklı sınırlar: C/N 20–30, KM ≤ %14 ve OLR ≤ 4,5 kg OKM/(m³·gün)."
        ),
        "tooltip.m1_card_recipe": (
            "Baz rasyona kıyasla her hammaddeden günde kaç ton beslenmesi gerektiğini gösterir. "
            "Tüm biyokimyasal ve stok kısıtları altında PuLP (CBC) doğrusal çözücüsüyle hesaplanır. "
            "Grinin üzerindeki petrol rengi çubuklar daha yüksek marj için artırılan kalemleri gösterir."
        ),
        "tooltip.m1_card_profit_constraints": (
            "Ek kârın kaynağını ve karışımın güvenlik sınırlarına ne kadar yaklaştığını açıklar. "
            "Finansal şelale, kısıt doluluk çubukları ve LP-ML denetim tablosunu bir arada sunar. "
            "%100 altı ve yeşil bant içi göstergeler güvenli işletme marjı kaldığını belirtir."
        ),
        "tooltip.m1_lp_ml_gap": (
            "Doğrusal olmayan ML metan tahmini ile doğrusal LP tahmini arasındaki yüzde farktır. "
            "(ML_metan - LP_metan) / LP_metan × 100 formülüyle şeffaflık için hesaplanır. "
            "±%5 içindeki küçük farklar doğrusal modelin biyolojik gerçeklikle uyumlu olduğunu gösterir."
        ),
        "tooltip.m1_temp_alpha": (
            "Reaktör sıcaklığının 38,5 °C optimumundan sapmasına göre metan verimini ölçekleyen katsayıdır. "
            "ML modelinin hedef sıcaklıktaki tahmininin 38,5 °C tahminine oranının [0,50, 1,10] aralığına kırpılmasıdır. "
            "1,000 değeri tam termal verimi, 0,90 altı değerler ise soğuma kaynaklı verim kaybını gösterir."
        ),
        "tooltip.m2_scenario": (
            "Arıza tespit motorunu test etmek için dört adet 168 saatlik sentetik SCADA akışından birini seçer. "
            "Gerçekçi günlük döngüler ve kademeli arıza profilleriyle deterministik olarak üretilir. "
            "Yanlış duruş önleme kanıtı için acidosis_onset ile ph_sensor_drift senaryolarını kıyaslayın."
        ),
        "tooltip.m2_window": (
            "Kıvılcım çizgilerinde ve tanısal grafiklerde kaç saatlik geçmiş pencerenin gösterileceğini seçer. "
            "Skorlamayı değiştirmeden 168 saatlik akışı son 48, 96 veya tüm 168 saate dilimler. "
            "Arıza tırmanışına odaklanmak için 48s, tüm referans için 168s kullanın."
        ),
        "tooltip.m2_rules_pop": (
            "Gerçek biyolojik arızaları sensör kalibrasyon kaymasından ayıran kuralları özetler. "
            "IsolationForest çok değişkenli skorunu pH, FOS/TAC, CH₄% ve sıcaklık kurallarıyla birleştirir. "
            "Yalnızca pH probu kaydığında tesis beslemesinin yanlışlıkla durdurulmasını önler."
        ),
        "tooltip.m2_status_banner": (
            "Reaktörün güncel sağlık durumunu, kök neden tanısını ve erken uyarı öncü süresini gösterir. "
            "Son saatteki çapraz sensör kuralları ve 6 saatlik IsolationForest anomali oranıyla belirlenir. "
            "NORMAL (yeşil) = sağlıklı; UYARI (sarı) = kontrol/kalibrasyon; KRİTİK (kırmızı) = acil müdahale."
        ),
        "tooltip.m2_actions_pop": (
            "Teşhis edilen kök nedene özel önceliklendirilmiş operatör müdahale adımlarını listeler. "
            "Alarm yorgunluğunu önlemek için ham tanı kodlarından deterministik olarak eşleştirilir. "
            "Adımları sırayla izleyin; prob sapmasında beslemeyi kesmeden kalibrasyon yapın."
        ),
        "tooltip.m2_sensor_temp": (
            "Metan üreten bakterilerin aktivitesini koruyan reaktör çekirdek sıcaklığıdır. "
            "Son saatlik ölçümü, 6 saatlik değişimi ve yeşil hedef bantlı trend çizgisini gösterir. "
            "İdeal mezofilik bant 37,0–40,0 °C'dir; 35,5 °C altı kritik ısıtıcı arızasıdır."
        ),
        "tooltip.m2_sensor_ph": (
            "Reaktör içi çamurun hat üstü pH probu tarafından ölçülen asitlik/alkalinite değeridir. "
            "Son pH değerini, 6 saatlik farkı ve güvenli bant içindeki eğilim çizgisini gösterir. "
            "Hedef aralık 6,8–7,4'tür; FOS/TAC yükselmeden tek başına düşüş prob sapması işaretidir."
        ),
        "tooltip.m2_sensor_ch4": (
            "Ham biyogaz içindeki metan yüzdesini ve biyolojik enerji dönüşüm sağlığını gösterir. "
            "Son yüzdeyi, 6 saatlik değişimi ve %53 alt sınırına göre trend çizgisini sunar. "
            "Sağlıklı rejimde %54–59 arasındadır; %51 altına iniş ciddi inhibisyon belirtisidir."
        ),
        "tooltip.m2_sensor_fostac": (
            "Uçucu yağ asitlerinin (FOS) toplam alkalinite tamponuna (TAC) oranını gösteren öncü belirteçtir. "
            "Kısa süreli besleme dalgalanmalarını süzmek için 12 saatlik kayan ortalamayla izlenir. "
            "Kararlı aralık 0,20–0,40'tır; ≥ 0,40 yükleme uyarısı, ≥ 0,50 ise asidoz kritik eşiğidir."
        ),
        "tooltip.m2_chart_card": (
            "Sensör trendlerini, çapraz sensör kanıtını ve ML anomali skorunu birleştiren tanı alanıdır. "
            "İkili eksenli telemetri, z-skoru sapmaları, ısı/gaz profili ve IsolationForest skorunu çizer. "
            "Kesikli dikey çizgiler ilk uyarı ve kritik eşiklerin aşıldığı saati işaretler."
        ),
    },
}


def t(key: str, lang: str = DEFAULT_LANGUAGE, **kwargs: object) -> str:
    """Translate a key into the selected language with optional format arguments."""
    selected_lang = lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    template = TRANSLATIONS[selected_lang].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template
