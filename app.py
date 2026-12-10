"""Streamlit entrypoint for BioEnergy Plant Decision Suite (ISA-101 HMI).

Provides cached deterministic data generation (`@st.cache_data`), cached ML
model training (`@st.cache_resource`), English-default UI with single-click
EN/TR switching, large 3-line clickable module cards, and interactive views for
Module 1 (Feedstock Optimizer) and Module 2 (Early Warning & Telemetry).
"""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from src.data.constants import (
    FEEDSTOCK_ORDER,
    FEEDSTOCKS,
    RANDOM_SEED,
    REFERENCE_EUR_TO_TL,
)
from src.data.feedstock_generator import generate_historical_feedstock_data
from src.data.telemetry_simulator import generate_telemetry
from src.models.anomaly_detector import (
    DigesterEarlyWarningEngine,
    train_early_warning_engine,
)
from src.models.yield_predictor import MethaneYieldPredictor, train_yield_predictor
from src.ui.i18n import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES, t
from src.ui.module1_view import render_module1
from src.ui.module2_view import render_module2
from src.ui.styles import inject_isa101_styles

APP_TITLE: str = "BioEnergy Plant Decision Suite"


@st.cache_data(show_spinner=False)
def load_historical_data() -> pd.DataFrame:
    """Generate and cache the 730-day synthetic historical feedstock dataset."""
    return generate_historical_feedstock_data(n_days=730, seed=RANDOM_SEED)


@st.cache_data(show_spinner=False)
def load_telemetry_data(scenario: str) -> pd.DataFrame:
    """Generate and cache 168-hour deterministic telemetry for a scenario."""
    return generate_telemetry(scenario=scenario, seed=RANDOM_SEED)


@st.cache_resource(show_spinner=False)
def load_yield_predictor() -> MethaneYieldPredictor:
    """Train and cache the GradientBoostingRegressor digital twin."""
    historical_df = load_historical_data()
    return train_yield_predictor(df=historical_df, seed=RANDOM_SEED)


@st.cache_resource(show_spinner=False)
def load_early_warning_engine() -> DigesterEarlyWarningEngine:
    """Train and cache the 10-run (1,680h) IsolationForest early warning engine."""
    return train_early_warning_engine(seed=RANDOM_SEED)


def _set_active_module(module_id: str) -> None:
    """Update active module in session_state."""
    st.session_state["active_module"] = module_id


def _render_methodology_popover_body(lang: str) -> None:
    """Render transparent synthetic data disclosure and Dec 2026 cost table."""
    st.info(t("app.synthetic_banner", lang))
    st.caption(t("nav.plant_summary_title", lang))
    st.markdown(t("methodology.intro", lang))
    st.markdown(t("methodology.fx_note", lang))
    st.markdown(f"**{t('methodology.table_title', lang)}**")

    rows = []
    for code in FEEDSTOCK_ORDER:
        spec = FEEDSTOCKS[code]
        rows.append(
            {
                t("methodology.col_code", lang): code,
                t("methodology.col_name", lang): t(f"feedstock.{code}", lang),
                t("methodology.col_dm", lang): round(spec.ts_pct * 100.0, 1),
                t("methodology.col_vs_dm", lang): round(spec.vs_of_ts_pct * 100.0, 1),
                t("methodology.col_vs_wet", lang): round(spec.vs_wet_pct * 100.0, 2),
                t("methodology.col_cn", lang): round(spec.cn_ratio, 1),
                t("methodology.col_bmp", lang): round(spec.bmp_nm3_per_ton_vs, 0),
                t("methodology.col_ch4_wet", lang): round(spec.methane_nm3_per_ton_wet, 2),
                t("methodology.col_cost_tl", lang): f"{spec.default_cost_tl_per_ton:,.0f}",
                t("methodology.col_cost_eur", lang): (
                    f"~{spec.default_cost_tl_per_ton / REFERENCE_EUR_TO_TL:.2f} €"
                ),
            }
        )
    st.dataframe(
        pd.DataFrame(rows),
        width="stretch",
        hide_index=True,
        alt=t("methodology.alt_table", lang),
    )
    st.markdown(t("methodology.energy_summary", lang))
    st.markdown(t("methodology.math_summary", lang))
    st.caption(t("methodology.financial_disclaimer", lang))


def main() -> None:
    """Configure ISA-101 header, clickable module cards, caching, and views."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_isa101_styles()

    if "active_module" not in st.session_state:
        st.session_state["active_module"] = "module1"

    lang = str(st.session_state.get("ui_lang_switch", DEFAULT_LANGUAGE))
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE

    # 1. Authoritative top header band: Title/Subtitle left + Methodology & EN|TR right
    col_brand, col_meth, col_lang = st.columns(
        [4.8, 1.3, 0.95],
        gap="small",
        vertical_alignment="center",
    )
    with col_brand:
        st.html(
            f"""
            <div>
                <h1 class="hmi-title">{escape(APP_TITLE)}</h1>
                <div class="hmi-subtitle">{escape(t("app.subtitle", lang))}</div>
            </div>
            """
        )
    with col_meth:
        with st.popover(
            t("nav.methodology_btn", lang),
            width="stretch",
            help=t("tooltip.nav_methodology", lang),
        ):
            _render_methodology_popover_body(lang)
    with col_lang:
        lang = str(
            st.segmented_control(
                t("nav.lang_aria", lang),
                options=list(SUPPORTED_LANGUAGES),
                default=DEFAULT_LANGUAGE,
                required=True,
                format_func=lambda code: code.upper(),
                label_visibility="collapsed",
                key="ui_lang_switch",
                help=t("tooltip.nav_language", lang),
                width="stretch",
            )
        )

    # 2. Option B: Bold control-room segment bar inside embedded track
    active_mod = str(st.session_state["active_module"])
    with st.container(key="nav_segment_track"):
        nav_c1, nav_c2 = st.columns(2, gap="small")
        with nav_c1:
            st.button(
                t("nav.mod1_title", lang),
                key="nav_seg_m1",
                type="primary" if active_mod == "module1" else "secondary",
                on_click=_set_active_module,
                args=("module1",),
                width="stretch",
            )
        with nav_c2:
            st.button(
                t("nav.mod2_title", lang),
                key="nav_seg_m2",
                type="primary" if active_mod == "module2" else "secondary",
                on_click=_set_active_module,
                args=("module2",),
                width="stretch",
            )

    if st.session_state["active_module"] == "module1":
        predictor = load_yield_predictor()
        render_module1(lang=lang, predictor=predictor)
    else:
        early_warning_engine = load_early_warning_engine()
        render_module2(
            lang=lang,
            engine=early_warning_engine,
            telemetry_loader=load_telemetry_data,
        )

    st.caption(t("app.footer", lang))


if __name__ == "__main__":
    main()
