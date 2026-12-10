# BioEnergy Plant Decision Suite - Biogas Feedstock Optimization & Digester Early Warning Platform

[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit_Cloud-0E7490?style=flat-square&logo=streamlit&logoColor=white)](https://bioenergy-plant-decision-suite.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-334155?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![UI Standard](https://img.shields.io/badge/UI-ISA--101_HMI-0E7490?style=flat-square)](docs/SPEC.md)
[![i18n](https://img.shields.io/badge/i18n-EN_%7C_TR-475569?style=flat-square)](src/ui/i18n.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](LICENSE)

> **Live Demo:** [**Launch BioEnergy Plant Decision Suite on Streamlit Cloud**](https://bioenergy-plant-decision-suite.streamlit.app/) (`https://bioenergy-plant-decision-suite.streamlit.app/`)  
> **Documentation:** [Türkçe Dokümantasyon (README.tr.md)](README.tr.md) | [Technical Specification (SPEC.md)](docs/SPEC.md) | [PRD (TR)](docs/PRD.md) | [Agile Roadmap (TR)](docs/AGILE_ROADMAP.md)
>
> **Türkçe Özet:** Bu açık kaynaklı portfolyo projesi; fiziksel sensör veya tesis erişimi gerektirmeden orta-büyük ölçekli bir mezofilik biyogaz tesisini (`1,5 MWe` CHP, `3.000 m³` reaktör, `120 ton/gün` kapasite) dijital laboratuvar olarak modeller. **Modül 1** (`GradientBoostingRegressor` + doğrusallaştırılmış `PuLP` optimizasyonu) günlük brüt hammadde marjını artırırken **Modül 2** (`1.680 saat` normal seriyle eğitilmiş `IsolationForest` + çapraz sensör kuralları) asidozu erken yakalar ve izole pH probu sapmasında gereksiz duruşları önler. Tam Türkçe dokümantasyon için [README.tr.md](README.tr.md) dosyasını inceleyebilirsiniz.

---

## 1. Executive Overview & Product Owner Value Proposition

`BioEnergy Plant Decision Suite` is an end-to-end decision-support platform designed at the intersection of **Technical Product Ownership**, **Industrial Engineering / Operations Research**, and **Applied Data Science** for circular bioenergy operations.

Rather than treating machine learning, mathematical optimization, and control-room UX as isolated scripts, this repository integrates them into a single modular, deterministic (`RANDOM_SEED = 42`), and reproducible product:
- **Zero Physical Access Required:** Runs completely on literature-grounded synthetic data (`730` daily feedstock records and `168`-hour telemetry streams across 4 field fault scenarios), with explicit transparency around synthetic boundaries and pre-O&M gross feedstock margin reporting.
- **Generic Reference Facility:** Zero real company, municipality, or plant names appear anywhere in code or docs; all parameters represent a generic `1.5 MWe` CHP (`36,000 kWh_el/day` ceiling), `3,000 m³` mesophilic digester, `120 t/day` wet-feed reference facility.
- **ISA-101 High-Performance HMI:** Built on a calm `#F4F5F7` control-room canvas with Industrial Petrol (`#0E7490`) interactions, no cluttered sidebar, form-stabilized popover controls, inline SVG sparklines, 3-part `?` tooltips on every card and control, **English default (`EN | TR` single-click toggle)**, and an **instant TL/EUR display toggle (`₺ | €`) with adjustable FX rate** (zero model retraining on switch).

---

## 2. Live Demo & Interface Preview

- **Production URL:** [`https://bioenergy-plant-decision-suite.streamlit.app/`](https://bioenergy-plant-decision-suite.streamlit.app/)
- **Interactive Experience:** Launches in **English (`EN`)** and **Turkish Lira (`₺`)** with instant **`EN | TR`** and **`₺ | €`** toggles in the top-right header bar, an adjustable **`EUR / TL Reference Rate`** inside `Prices & Tariff`, and an expandable **`ⓘ Methodology`** popover detailing all literature parameters and live cost assumptions.

### Module 1 - Feedstock Ration Optimizer
![Module 1 - Feedstock Ration Optimizer](docs/images/01_feedstock_optimizer.png)
*Module 1 (Feedstock Optimizer - shown in EUR view via the top-right ₺ | € toggle): ISA-101 single-screen decision dashboard displaying ML-audited +19.2% daily gross margin uplift (€981/day, ≈ 54,450 ₺/day), Biochemical Balance in the Safe Band (C/N 20.0, DM 14.0%, OLR 4.50), Baseline vs. Optimized Recipe comparison, and Financial Waterfall.*

### Module 2 - Acidosis Early Warning (32h Lead Time)
![Module 2 - Acidosis Early Warning](docs/images/02_early_warning_acidosis.png)
*Module 2 (Early Warning & Telemetry - Acidosis Onset): Critical alert raised with a 32-hour early-warning lead time (first warning at hour 76, critical at hour 108), sensor status cards, and dual-axis pH vs. FOS/TAC telemetry.*

### Module 2 - Isolated pH Sensor Drift Proof (Zero False Critical Alarms)
![Module 2 - Isolated pH Sensor Drift Proof](docs/images/03_ph_drift_proof.png)
*Module 2 (Cross-Sensor Acidosis vs. Drift Proof): Isolated pH probe calibration drift stays at Warning with zero false critical alarms, instructing "Do Not Halt Feeding" because FOS/TAC (0.276) and CH4% (56.50%) remain healthy.*

---

## 3. Architecture & Key Modules

### Module 1 - Feedstock Ration Optimizer ("Predict-then-Optimize + Non-Linear Digital Twin Audit")
- **ML Digital Twin (`src/models/yield_predictor.py`):** `GradientBoostingRegressor` trained on `730` deterministic daily records (`80/20` holdout split: **`R² = 0.9816`**, **`MAE = 89.16 Nm³/day`**, **`RMSE = 118.38 Nm³/day`**) capturing asymmetric mesophilic temperature effects, `C/N` inhibition, `OLR` overloading penalties, and co-digestion synergy.
- **Linearized LP Solver (`src/models/optimizer.py`):** `PuLP` (`CBC`) maximizes daily gross margin (`Electricity Revenue - Net Feedstock Cost`) with temperature-adjusted effective yields (`alpha(T)` in `[0.50, 1.10]`) and **cross-multiplied linearized constraints** (no non-linear ratio approximations):
  - Carbon-to-Nitrogen balance (`20 <= C/N <= 30`): $\sum (C_i - 20 N_i) x_i \ge 0$ and $\sum (C_i - 30 N_i) x_i \le 0$
  - In-tank Dry Matter ceiling (`DM% <= 14.0%` default): $\sum (\text{DM}_i - \text{DM}_{\max}) x_i \le 0$
  - Organic Loading Rate ceiling (`OLR <= 4.5 kg VS/(m³·day)`): $\frac{\sum (\text{VS}_{\text{wet},i} \cdot 1000 \cdot x_i)}{3000} \le \text{OLR}_{\max}$
  - Total wet feed (`30-120 t/day`), feedstock min/max bounds, CHP electrical cap (`36,000 kWh/day`), and `food_waste` negative cost (gate-fee) support.
- **Verified Default Benchmark (`38.5 °C`, `5.80 TL/kWh`, `seed=42`):**
  - Baseline Ration (`100 t/day`): `3,647.7 Nm³ CH4/day` | `45,694.41 TL/day` ML-audited gross margin
  - Optimized Ration (`112.9 t/day`, `C/N = 20.00`, `DM = 14.00%`, `OLR = 4.50`): `3,951.7 Nm³ CH4/day` (`+8.33%`) | **`54,449.53 TL/day`** ML-audited gross margin (**`+19.16%`** uplift; LP gross margin `56,293.06 TL/day` reported transparently alongside ML).
- **Infeasibility Diagnostics:** Contradictory bounds or tight ceilings never crash the app; raw diagnostic codes (`bounds_conflict`, `olr_infeasible`, `dm_infeasible`, `cn_infeasible`, `combined_constraints_infeasible`) map to actionable relaxation guidance.

### Module 2 - Digital Tank Telemetry & Early Warning Engine
- **Multivariate Anomaly Model (`src/models/anomaly_detector.py`):** `StandardScaler` + `IsolationForest(n_estimators=150, contamination=0.02, random_state=42)` trained on **10 deterministic normal runs (`1,680 hours`)** using raw sensors plus 4 engineered rolling/rate-of-change features (`ph_delta_6h`, `temp_slope_6h`, `fostac_rolling_12h`, `ch4_drop_rate_6h`).
- **Cross-Sensor Consistency & Anti-Alarm-Fatigue Separation:**
  - `acidosis_onset`: Elevated `FOS/TAC` and dropping `CH4%` followed by `pH` drop -> escalates from `warning` (hour `76`) to `critical` (hour `108`, **`32h` early-warning lead time**), recommending `-30%` feed reduction and alkalinity buffering.
  - `heater_failure`: Temperature drop below `37.0 °C` / `35.5 °C` -> `warning` (hour `75`) to `critical` (hour `92`, **`17h` lead time**).
  - `ph_sensor_drift`: Isolated `pH` downward drift while `FOS/TAC`, `CH4%`, and `temperature_c` remain healthy -> stays **`warning` (`0` false critical alarms)** and explicitly instructs **`do_not_halt_feeding`** + **`calibrate_ph_probe`**.
  - `normal_operation`: Healthy mesophilic band -> **`normal`** (`0` alarms).

### Module 3 - Product Management Package (`docs/`)
- [docs/SPEC.md](docs/SPEC.md): Technical specification, linearized formulations, telemetry schema, and `i18n` contract.
- [docs/PRD.md](docs/PRD.md): Product vision, personas, ISA-101 design rationale, North Star KPI dictionary, and requirements (Turkish).
- [docs/AGILE_ROADMAP.md](docs/AGILE_ROADMAP.md): 6 Gherkin (`Given / When / Then`) User Stories, 3-phase Agile roadmap, field risk register, and Mermaid architecture diagram (Turkish).

---

## 4. Transparent Economic & Biochemical Assumptions (Dec 2026 Scale)

All optimizations execute strictly in **Turkish Lira (TL / ₺)**. The **December 2026 reference FX rate (`1 EUR = 55.50 TL`)** is used as the default baseline and can be adjusted live from the UI (`20.0 - 150.0`), with currency conversion performed solely in the presentation layer (`src/ui/currency.py`) so solver determinism stays untouched.

| Raw Code         | Feedstock            | DM (%) | VS/DM (%) | Wet VS (%) | Intrinsic C/N | BMP (Nm³/t VS) | Wet CH4 (Nm³/t) | Default Cost (TL/t)    | Approx. Scale (€/t) | Default Bounds (t/day) |
| ---------------- | -------------------- | -----: | --------: | ---------: | ------------: | -------------: | --------------: | ---------------------- | ------------------: | ---------------------: |
| `cow_manure`     | Cattle Manure        |   8.5% |     80.0% |      6.80% |          17.0 |            210 |           14.28 | `175 TL`               | ~3.15 €             |                50 - 80 |
| `corn_silage`    | Corn Silage          |  32.0% |     95.0% |     30.40% |          37.9 |            340 |          103.36 | `1,950 TL`             | ~35.14 €            |                 0 - 20 |
| `food_waste`     | Food & Market Waste  |  20.0% |     90.0% |     18.00% |          18.0 |            450 |           81.00 | `-75 TL` *(gate fee)*  | ~-1.35 €            |                 0 - 15 |
| `poultry_manure` | Poultry Manure       |  26.0% |     75.0% |     19.50% |           8.0 |            260 |           50.70 | `260 TL`               | ~4.68 €             |                 0 - 12 |
| `agri_residue`   | Agricultural Residue |  18.0% |     88.0% |     15.84% |          40.0 |            280 |           44.35 | `465 TL`               | ~8.38 €             |                 0 - 20 |

- **Energy & Tariff Assumptions:** $1\text{ Nm}^3\text{ CH}_4 \approx 9.97\text{ kWh}_{\text{th}}$, CHP electrical efficiency $\eta_{\text{el}} = 39.0\%$ ($3.8883\text{ kWh}_{\text{el}}/\text{Nm}^3$), default feed-in tariff `5.80 TL/kWh` (~`0.105 EUR/kWh`, adjustable `3.50 - 9.00 TL/kWh`) -> **`22.5521 TL/Nm³ CH4`** (~`0.406 EUR/Nm³`).
- **Financial Scope Note:** Profit figures represent **gross feedstock margin** (`Electricity Revenue - Net Feedstock Cost`) prior to fixed plant O&M, staffing, digestate handling, and CAPEX depreciation. Both baseline and optimized rations are evaluated consistently via the ML Digital Twin.

---

## 5. Synthetic Data Transparency Statement

All historical feedstock records (`N = 730` days) and hourly digester telemetry (`168` hours per scenario) are deterministically generated (`RANDOM_SEED = 42`) from published anaerobic digestion ranges (KTBL, FNR Biogas Guide, Weiland 2010). This repository serves as an open-source digital laboratory and decision-support showcase; real-plant deployment requires laboratory BMP assays and site SCADA sensor calibration.

---

## 6. Quick Start & Testing

```bash
# 1. Clone the repository
git clone https://github.com/ZahidNabiCelik/bioenergy-plant-decision-suite.git
cd bioenergy-plant-decision-suite

# 2. Create and activate a virtual environment (Python 3.11+)
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the test suite (28 tests across data, optimizer, early warning, currency, and i18n)
pytest -v

# 5. Launch the Streamlit application
streamlit run app.py
```

---

## 7. Repository Structure

```text
bioenergy-plant-decision-suite/
├── .streamlit/
│   └── config.toml                 # Industrial Petrol (#0E7490) ISA-101 light theme
├── app.py                          # Root Streamlit entrypoint (@st.cache_data & lazy @st.cache_resource)
├── requirements.txt                # Streamlit Community Cloud verified dependencies
├── README.md                       # Primary portfolio documentation (EN + TR summary)
├── README.tr.md                    # Full Turkish documentation
├── LICENSE                         # MIT License
├── docs/
│   ├── images/
│   │   ├── 01_feedstock_optimizer.png    # Module 1 ISA-101 dashboard screenshot (EUR display toggle active)
│   │   ├── 02_early_warning_acidosis.png # Module 2 acidosis critical warning screenshot
│   │   └── 03_ph_drift_proof.png         # Module 2 pH drift cross-sensor proof screenshot
│   ├── SPEC.md                     # Technical specification & mathematical formulations
│   ├── PRD.md                      # Product Requirements Document (TR)
│   └── AGILE_ROADMAP.md            # Gherkin User Stories, 3-phase roadmap & Mermaid diagram (TR)
├── src/
│   ├── data/
│   │   ├── constants.py            # RANDOM_SEED=42, PlantConfig, 5-feedstock parameters, BASELINE_RATION
│   │   ├── feedstock_generator.py  # 730-day deterministic non-linear yield dataset generator
│   │   └── telemetry_simulator.py  # 4-scenario 168h hourly telemetry simulator & 10-run training set
│   ├── models/
│   │   ├── yield_predictor.py      # GradientBoostingRegressor Digital Twin & alpha(T) correction
│   │   ├── optimizer.py            # PuLP (CBC) linearized LP optimizer + ML audit & infeasibility codes
│   │   └── anomaly_detector.py     # IsolationForest (1,680h) + cross-sensor root-cause action engine
│   └── ui/
│       ├── styles.py               # ISA-101 CSS tokens, Plotly layout helper, SVG sparklines, tooltips
│       ├── currency.py             # Presentation-layer TL / EUR conversion & secondary-pill formatting
│       ├── i18n.py                 # Centralized EN/TR dictionary & 3-part tooltip translations
│       ├── module1_view.py         # Module 1 command strip, KPI cards, waterfall & constraint bars
│       └── module2_view.py         # Module 2 alarm-first banner, sparkline cards & 4-tab diagnostics
└── tests/
    ├── test_data.py                # Constants, baseline feasibility & telemetry physical signature tests
    ├── test_optimizer.py           # Linearized C/N, DM%, OLR, gate fee & infeasibility code tests
    ├── test_anomaly.py             # 4-scenario classification & acidosis vs. pH drift separation tests
    ├── test_currency.py            # TL/EUR conversion, negative gate-fee formatting & pill flip tests
    └── test_i18n.py                # EN/TR parity, format-token consistency, tooltips & zero em-dash tests
```

---

## License

Released under the [MIT License](LICENSE).
