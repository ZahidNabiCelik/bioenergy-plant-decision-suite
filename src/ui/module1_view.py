"""ISA-101 HMI view for Module 1: Feedstock Ration & Net Margin Optimizer."""

from __future__ import annotations

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.data.constants import (
    FEEDSTOCK_ORDER,
    FEEDSTOCKS,
    PLANT_CONFIG,
)
from src.models.optimizer import (
    OptimizationInputs,
    OptimizationResult,
    optimize_ration,
)
from src.models.yield_predictor import MethaneYieldPredictor
from src.ui.currency import (
    DEFAULT_CURRENCY,
    DEFAULT_FX_RATE,
    FX_RATE_STEP,
    MAX_FX_RATE,
    MIN_FX_RATE,
    convert_from_tl,
    currency_label,
    currency_symbol,
    format_money,
    format_secondary_pill,
)
from src.ui.i18n import MODULE1_PRESET_CODES, t
from src.ui.styles import (
    ACCENT_PETROL,
    NEUTRAL_BAR,
    PLOTLY_CONFIG,
    STATUS_CRITICAL,
    STATUS_OK,
    STATUS_WARNING,
    apply_isa101_layout,
    render_tooltip_icon,
)

_PRESET_OVERRIDES: dict[str, dict[str, object]] = {
    "standard_operation": {
        "temp": PLANT_CONFIG.optimal_temp_c,
        "elec": PLANT_CONFIG.default_electricity_price_tl,
        "max_dm": PLANT_CONFIG.default_max_dm_pct * 100.0,
        "max_olr": PLANT_CONFIG.max_olr_kg_vs_m3_day,
        "costs": {},
        "bounds": {},
    },
    "high_silage_cost": {
        "temp": PLANT_CONFIG.optimal_temp_c,
        "elec": PLANT_CONFIG.default_electricity_price_tl,
        "max_dm": 14.0,
        "max_olr": 4.5,
        "costs": {"corn_silage": 2800.0},
        "bounds": {},
    },
    "food_waste_opportunity": {
        "temp": PLANT_CONFIG.optimal_temp_c,
        "elec": PLANT_CONFIG.default_electricity_price_tl,
        "max_dm": 14.0,
        "max_olr": 4.5,
        "costs": {"food_waste": -350.0},
        "bounds": {"food_waste": (0.0, 25.0)},
    },
    "cold_reactor_35c": {
        "temp": 35.0,
        "elec": PLANT_CONFIG.default_electricity_price_tl,
        "max_dm": 14.0,
        "max_olr": 4.0,
        "costs": {},
        "bounds": {},
    },
}


def _default_m1_cfg() -> dict[str, object]:
    """Return a fresh canonical copy of default Module 1 settings."""
    return {
        "preset": MODULE1_PRESET_CODES[0],
        "left_view": "chart",
        "temp": float(PLANT_CONFIG.optimal_temp_c),
        "elec": float(PLANT_CONFIG.default_electricity_price_tl),
        "max_dm": float(PLANT_CONFIG.default_max_dm_pct * 100.0),
        "max_olr": float(PLANT_CONFIG.max_olr_kg_vs_m3_day),
        "costs": {
            code: float(FEEDSTOCKS[code].default_cost_tl_per_ton)
            for code in FEEDSTOCK_ORDER
        },
        "bounds": {
            code: (
                float(FEEDSTOCKS[code].default_min_tons_day),
                float(FEEDSTOCKS[code].default_max_tons_day),
            )
            for code in FEEDSTOCK_ORDER
        },
    }


def _apply_preset_to_state(preset_code: str) -> None:
    """Populate Module 1 canonical state from a named preset and bump form version."""
    preset = _PRESET_OVERRIDES.get(preset_code, _PRESET_OVERRIDES["standard_operation"])
    cfg = st.session_state["m1_cfg"]
    cfg["preset"] = preset_code
    cfg["temp"] = float(preset["temp"])  # type: ignore[arg-type]
    cfg["elec"] = float(preset["elec"])  # type: ignore[arg-type]
    cfg["max_dm"] = float(preset["max_dm"])  # type: ignore[arg-type]
    cfg["max_olr"] = float(preset["max_olr"])  # type: ignore[arg-type]

    cost_overrides: dict[str, float] = preset["costs"]  # type: ignore[assignment]
    bound_overrides: dict[str, tuple[float, float]] = preset["bounds"]  # type: ignore[assignment]
    for code in FEEDSTOCK_ORDER:
        spec = FEEDSTOCKS[code]
        cfg["costs"][code] = float(cost_overrides.get(code, spec.default_cost_tl_per_ton))
        cfg["bounds"][code] = bound_overrides.get(
            code,
            (float(spec.default_min_tons_day), float(spec.default_max_tons_day)),
        )
    st.session_state["m1_form_ver"] = int(st.session_state.get("m1_form_ver", 0)) + 1


def _ensure_m1_state() -> None:
    """Initialize canonical state and monotonic form version counter."""
    if "m1_cfg" not in st.session_state:
        st.session_state["m1_cfg"] = _default_m1_cfg()
    if "m1_form_ver" not in st.session_state:
        st.session_state["m1_form_ver"] = 0
    if "eur_tl_rate" not in st.session_state:
        st.session_state["eur_tl_rate"] = float(DEFAULT_FX_RATE)
    cfg = st.session_state["m1_cfg"]
    st.session_state["m1_preset"] = str(cfg["preset"])
    st.session_state["m1_left_view"] = str(cfg["left_view"])


def _on_preset_change(widget_key: str) -> None:
    selected_preset = str(st.session_state[widget_key])
    st.session_state["m1_preset"] = selected_preset
    _apply_preset_to_state(selected_preset)


def _on_view_mode_change(widget_key: str) -> None:
    selected_view = str(st.session_state[widget_key])
    st.session_state["m1_left_view"] = selected_view
    st.session_state["m1_cfg"]["left_view"] = selected_view


def _on_reset_click() -> None:
    default_preset = MODULE1_PRESET_CODES[0]
    st.session_state["m1_preset"] = default_preset
    st.session_state["eur_tl_rate"] = float(DEFAULT_FX_RATE)
    for preset_widget_key in ("m1_preset_select_en", "m1_preset_select_tr"):
        if preset_widget_key in st.session_state:
            st.session_state[preset_widget_key] = default_preset
    _apply_preset_to_state(default_preset)


def _build_horizontal_ration_chart(
    lang: str,
    baseline_ration: dict[str, float],
    optimized_ration: dict[str, float],
) -> go.Figure:
    """Create calm horizontal grouped bar chart comparing baseline vs optimized recipe."""
    ordered_codes = list(reversed(FEEDSTOCK_ORDER))
    labels = [t(f"feedstock.{code}", lang) for code in ordered_codes]
    base_vals = [baseline_ration[code] for code in ordered_codes]
    opt_vals = [optimized_ration[code] for code in ordered_codes]

    fig = go.Figure(
        data=[
            go.Bar(
                name=t("module1.series_baseline", lang),
                y=labels,
                x=base_vals,
                orientation="h",
                marker_color=NEUTRAL_BAR,
                text=[f"{v:.1f}" for v in base_vals],
                textposition="outside",
            ),
            go.Bar(
                name=t("module1.series_optimized", lang),
                y=labels,
                x=opt_vals,
                orientation="h",
                marker_color=ACCENT_PETROL,
                text=[f"{v:.1f}" for v in opt_vals],
                textposition="outside",
            ),
        ]
    )
    max_bar = max([*base_vals, *opt_vals, 10.0])
    fig.update_layout(
        barmode="group",
        xaxis_title=t("module1.chart_ration_xaxis", lang),
    )
    apply_isa101_layout(fig, height=345, margin=dict(l=24, r=42, t=20, b=52))
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#EEF2F6",
        automargin=True,
        title_standoff=10,
        range=[0.0, max_bar * 1.18],
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def _build_financial_waterfall(
    lang: str,
    result: OptimizationResult,
    display_currency: str,
    fx_rate: float,
) -> go.Figure:
    """Create Plotly waterfall bridging baseline gross margin to optimized margin."""
    assert result.optimized is not None
    base = result.baseline
    opt = result.optimized

    base_val = convert_from_tl(base.net_daily_profit_tl, display_currency, fx_rate)
    elec_delta = convert_from_tl(
        opt.electricity_revenue_tl_day - base.electricity_revenue_tl_day,
        display_currency,
        fx_rate,
    )
    cost_margin_delta = convert_from_tl(
        -(opt.feedstock_cost_tl_day - base.feedstock_cost_tl_day),
        display_currency,
        fx_rate,
    )
    opt_val = convert_from_tl(opt.net_daily_profit_tl, display_currency, fx_rate)
    curr_code = currency_label(display_currency, lang)

    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "total"],
            x=[
                t("module1.wf_base", lang),
                t("module1.wf_elec_delta", lang),
                t("module1.wf_cost_delta", lang),
                t("module1.wf_opt", lang),
            ],
            y=[base_val, elec_delta, cost_margin_delta, opt_val],
            text=[
                f"{base_val:,.0f}",
                f"{elec_delta:+,.0f}",
                f"{cost_margin_delta:+,.0f}",
                f"{opt_val:,.0f}",
            ],
            textposition="outside",
            connector={"line": {"color": "#CBD5E1", "width": 1.2}},
            increasing={"marker": {"color": STATUS_OK}},
            decreasing={"marker": {"color": STATUS_CRITICAL}},
            totals={"marker": {"color": ACCENT_PETROL}},
        )
    )
    apply_isa101_layout(fig, height=325, show_legend=False, margin=dict(l=28, r=24, t=28, b=36))
    fig.update_yaxes(
        title_text=t("module1.wf_yaxis", lang, curr=curr_code),
        automargin=True,
        title_standoff=16,
        tickformat=",.0f",
    )
    return fig


def _render_kpi_cards(
    lang: str,
    result: OptimizationResult,
    max_dm_pct_ui: float,
    max_olr: float,
    display_currency: str,
    fx_rate: float,
) -> None:
    """Render 4 low-profile ISA-101 KPI cards with edge-safe 3-part tooltips."""
    assert result.optimized is not None
    opt = result.optimized

    uplift_pct = result.profit_uplift_pct or 0.0
    uplift_day = result.profit_uplift_tl_day or 0.0
    uplift_year = result.profit_uplift_tl_year or 0.0
    ch4_delta = result.methane_uplift_nm3 or 0.0
    ch4_pct = result.methane_uplift_pct or 0.0

    profit_pill_cls = "hmi-pill--ok" if uplift_day >= 0 else "hmi-pill--warn"
    profit_arrow = "▲" if uplift_day >= 0 else "▼"
    ch4_pill_cls = "hmi-pill--ok" if ch4_delta >= 0 else "hmi-pill--warn"
    ch4_arrow = "▲" if ch4_delta >= 0 else "▼"

    curr_code = currency_label(display_currency, lang)
    day_suffix = t("module1.suffix_day", lang)
    year_suffix = t("module1.suffix_year", lang)
    daily_main = format_money(opt.net_daily_profit_tl, display_currency, fx_rate, decimals=0)
    daily_sec = format_secondary_pill(
        opt.net_daily_profit_tl,
        display_currency,
        fx_rate,
        suffix=day_suffix,
        decimals=0,
    )
    annual_main = format_money(opt.net_annual_profit_tl, display_currency, fx_rate, decimals=0)
    annual_uplift = format_money(
        uplift_year,
        display_currency,
        fx_rate,
        decimals=0,
        signed=True,
    )
    annual_sec = format_secondary_pill(
        opt.net_annual_profit_tl,
        display_currency,
        fx_rate,
        suffix=year_suffix,
        decimals=0,
    )

    c1, c2, c3, c4 = st.columns(4, gap="small")

    with c1:
        tip_1 = render_tooltip_icon(t("tooltip.m1_kpi_daily_profit", lang), align="left")
        st.html(
            f"""
            <div class="hmi-kpi">
                <div class="hmi-kpi-header">
                    <span class="hmi-kpi-label">{escape(t("module1.kpi_net_daily_title", lang, curr=curr_code))}</span>
                    {tip_1}
                </div>
                <div class="hmi-kpi-value">{escape(daily_main)}</div>
                <div class="hmi-kpi-sub">
                    <span class="hmi-pill {profit_pill_cls}">{profit_arrow} {uplift_pct:+.1f}%</span>
                    <span class="hmi-pill hmi-pill--neutral">{escape(daily_sec)}</span>
                </div>
            </div>
            """
        )

    with c2:
        tip_2 = render_tooltip_icon(t("tooltip.m1_kpi_methane", lang), align="center")
        st.html(
            f"""
            <div class="hmi-kpi">
                <div class="hmi-kpi-header">
                    <span class="hmi-kpi-label">{escape(t("module1.kpi_ml_methane", lang))}</span>
                    {tip_2}
                </div>
                <div class="hmi-kpi-value">{opt.ml_methane_nm3:,.0f} Nm³</div>
                <div class="hmi-kpi-sub">
                    <span class="hmi-pill {ch4_pill_cls}">{ch4_arrow} {ch4_delta:+,.0f} Nm³ ({ch4_pct:+.1f}%)</span>
                    <span>{escape(t("module1.kpi_methane_lp_note", lang, lp=opt.lp_methane_nm3, delta=opt.lp_vs_ml_delta_pct))}</span>
                </div>
            </div>
            """
        )

    with c3:
        tip_3 = render_tooltip_icon(t("tooltip.m1_kpi_annual_profit", lang), align="center")
        st.html(
            f"""
            <div class="hmi-kpi">
                <div class="hmi-kpi-header">
                    <span class="hmi-kpi-label">{escape(t("module1.kpi_ml_annual_profit", lang, curr=curr_code))}</span>
                    {tip_3}
                </div>
                <div class="hmi-kpi-value">{escape(annual_main)}</div>
                <div class="hmi-kpi-sub">
                    <span class="hmi-pill {profit_pill_cls}">{profit_arrow} {escape(annual_uplift)}{escape(year_suffix)}</span>
                    <span class="hmi-pill hmi-pill--neutral">{escape(annual_sec)}</span>
                </div>
            </div>
            """
        )

    with c4:
        cn_ok = PLANT_CONFIG.cn_min - 1e-2 <= opt.cn_ratio <= PLANT_CONFIG.cn_max + 1e-2
        dm_ok = opt.dm_pct * 100.0 <= max_dm_pct_ui + 1e-2
        olr_ok = opt.olr <= max_olr + 1e-2
        badge_cls = "hmi-pill--ok" if (cn_ok and dm_ok and olr_ok) else "hmi-pill--warn"
        tip_4 = render_tooltip_icon(t("tooltip.m1_kpi_biochem", lang), align="right")
        st.html(
            f"""
            <div class="hmi-kpi">
                <div class="hmi-kpi-header">
                    <span class="hmi-kpi-label">{escape(t("module1.kpi_chem_title", lang))}</span>
                    <span style="display:inline-flex; align-items:center; gap:0.35rem;">
                        <span class="hmi-pill {badge_cls}">{escape(t("module1.con_safe_ok", lang))}</span>
                        {tip_4}
                    </span>
                </div>
                <div class="hmi-chem-grid">
                    <div class="hmi-chem-cell">
                        <div class="hmi-chem-cell-k">{escape(t("module1.kpi_cn", lang))}</div>
                        <div class="hmi-chem-cell-v">{opt.cn_ratio:.1f}</div>
                    </div>
                    <div class="hmi-chem-cell">
                        <div class="hmi-chem-cell-k">{escape(t("module1.kpi_dm", lang))}</div>
                        <div class="hmi-chem-cell-v">{opt.dm_pct * 100.0:.1f}%</div>
                    </div>
                    <div class="hmi-chem-cell">
                        <div class="hmi-chem-cell-k">{escape(t("module1.kpi_olr", lang))}</div>
                        <div class="hmi-chem-cell-v">{opt.olr:.2f}</div>
                    </div>
                </div>
            </div>
            """
        )


def _render_constraint_bars(
    lang: str,
    result: OptimizationResult,
    max_dm_pct_ui: float,
    max_olr: float,
) -> None:
    """Render horizontal ISA-101 constraint utilization bars with safe-zone bands."""
    assert result.optimized is not None
    opt = result.optimized

    cn_pct = min(max((opt.cn_ratio / 40.0) * 100.0, 0.0), 100.0)
    cn_safe_left = (PLANT_CONFIG.cn_min / 40.0) * 100.0
    cn_safe_width = ((PLANT_CONFIG.cn_max - PLANT_CONFIG.cn_min) / 40.0) * 100.0

    dm_val = opt.dm_pct * 100.0
    dm_pct = min(max((dm_val / max(max_dm_pct_ui, 1.0)) * 100.0, 0.0), 100.0)
    dm_color = STATUS_WARNING if dm_pct >= 96.0 else ACCENT_PETROL

    olr_pct = min(max((opt.olr / max(max_olr, 0.5)) * 100.0, 0.0), 100.0)
    olr_color = STATUS_WARNING if olr_pct >= 96.0 else ACCENT_PETROL

    feed_pct = min(max((opt.total_tons / PLANT_CONFIG.max_daily_feed_tons) * 100.0, 0.0), 100.0)
    feed_safe_left = (PLANT_CONFIG.min_daily_feed_tons / PLANT_CONFIG.max_daily_feed_tons) * 100.0
    feed_safe_width = 100.0 - feed_safe_left

    html = f"""
    <div style="padding: 0.2rem 0.1rem;">
        <div class="hmi-constraint">
            <div class="hmi-constraint-head">
                <span class="hmi-constraint-name">{escape(t("module1.con_cn", lang))}</span>
                <span class="hmi-constraint-val">{opt.cn_ratio:.2f} / 20–30</span>
            </div>
            <div class="hmi-bar-track">
                <div class="hmi-bar-safe" style="left:{cn_safe_left:.1f}%; width:{cn_safe_width:.1f}%;"></div>
                <div class="hmi-bar-fill" style="width:{cn_pct:.1f}%; background:{STATUS_OK};"></div>
            </div>
        </div>
        <div class="hmi-constraint">
            <div class="hmi-constraint-head">
                <span class="hmi-constraint-name">{escape(t("module1.con_dm", lang, limit=max_dm_pct_ui))}</span>
                <span class="hmi-constraint-val">{dm_val:.2f}% / {max_dm_pct_ui:.1f}%</span>
            </div>
            <div class="hmi-bar-track">
                <div class="hmi-bar-fill" style="width:{dm_pct:.1f}%; background:{dm_color};"></div>
            </div>
        </div>
        <div class="hmi-constraint">
            <div class="hmi-constraint-head">
                <span class="hmi-constraint-name">{escape(t("module1.con_olr", lang, limit=max_olr))}</span>
                <span class="hmi-constraint-val">{opt.olr:.2f} / {max_olr:.1f}</span>
            </div>
            <div class="hmi-bar-track">
                <div class="hmi-bar-fill" style="width:{olr_pct:.1f}%; background:{olr_color};"></div>
            </div>
        </div>
        <div class="hmi-constraint">
            <div class="hmi-constraint-head">
                <span class="hmi-constraint-name">{escape(t("module1.con_feed", lang, limit=PLANT_CONFIG.max_daily_feed_tons))}</span>
                <span class="hmi-constraint-val">{opt.total_tons:.1f} / {PLANT_CONFIG.max_daily_feed_tons:.0f} t</span>
            </div>
            <div class="hmi-bar-track">
                <div class="hmi-bar-safe" style="left:{feed_safe_left:.1f}%; width:{feed_safe_width:.1f}%;"></div>
                <div class="hmi-bar-fill" style="width:{feed_pct:.1f}%; background:{ACCENT_PETROL};"></div>
            </div>
        </div>
    </div>
    """
    st.html(html)


def render_module1(
    lang: str,
    predictor: MethaneYieldPredictor,
    display_currency: str = DEFAULT_CURRENCY,
    fx_rate: float = DEFAULT_FX_RATE,
) -> None:
    """Render ISA-101 single-screen feedstock optimization dashboard."""
    _ensure_m1_state()
    curr_code = currency_label(display_currency, lang)
    curr_sym = currency_symbol(display_currency)

    # 1. Single-row Top Command Strip
    with st.container(border=True):
        c_preset, c_p1, c_p2, c_p3, c_reset, c_status = st.columns(
            [1.65, 1.05, 1.05, 1.15, 0.72, 1.25],
            gap="small",
            vertical_alignment="bottom",
        )

        with c_preset:
            preset_key = f"m1_preset_select_{lang}"
            current_preset = str(st.session_state["m1_preset"])
            st.selectbox(
                t("module1.preset_label", lang),
                options=list(MODULE1_PRESET_CODES),
                index=list(MODULE1_PRESET_CODES).index(current_preset),
                format_func=lambda code: t(f"module1.preset.{code}", lang),
                key=preset_key,
                on_change=_on_preset_change,
                args=(preset_key,),
                help=t("tooltip.m1_preset", lang),
            )

        cfg = st.session_state["m1_cfg"]
        ver = int(st.session_state["m1_form_ver"])

        with c_p1:
            with st.popover(
                t("module1.pop_prices", lang, sym=curr_sym),
                width="stretch",
                help=t("tooltip.m1_pop_prices", lang),
            ):
                with st.form(key=f"m1_prices_form_{ver}", border=False):
                    fx_in = st.number_input(
                        t("module1.fx_rate_label", lang),
                        min_value=MIN_FX_RATE,
                        max_value=MAX_FX_RATE,
                        value=float(fx_rate),
                        step=FX_RATE_STEP,
                        format="%.2f",
                        key=f"m1_f_fx_{ver}",
                        help=t("tooltip.m1_fx_rate", lang),
                    )
                    st.markdown(f"**{t('module1.controls_prices', lang)}**")
                    elec_in = st.slider(
                        t("module1.slider_elec_price", lang),
                        min_value=PLANT_CONFIG.electricity_price_min_tl,
                        max_value=PLANT_CONFIG.electricity_price_max_tl,
                        value=float(cfg["elec"]),
                        step=0.10,
                        key=f"m1_f_elec_{ver}",
                        help=t("tooltip.m1_slider_elec", lang),
                    )
                    st.caption(
                        t(
                            "module1.fx_equiv_kwh",
                            lang,
                            eur=format_money(elec_in, "EUR", float(fx_in), decimals=3),
                        )
                    )
                    cost_inputs: dict[str, float] = {}
                    for code in FEEDSTOCK_ORDER:
                        spec = FEEDSTOCKS[code]
                        cost_inputs[code] = float(
                            st.slider(
                                t("module1.cost_slider_label", lang, name=t(f"feedstock.{code}", lang)),
                                min_value=float(spec.cost_min_tl_per_ton),
                                max_value=float(spec.cost_max_tl_per_ton),
                                value=float(cfg["costs"][code]),
                                step=25.0,
                                key=f"m1_f_cost_{code}_{ver}",
                                help=t("tooltip.m1_slider_cost", lang),
                            )
                        )
                        st.caption(
                            t(
                                "module1.fx_equiv_ton",
                                lang,
                                eur=format_money(
                                    cost_inputs[code],
                                    "EUR",
                                    float(fx_in),
                                    decimals=2,
                                ),
                            )
                        )
                    st.caption(t("module1.gate_fee_hint", lang))
                    if st.form_submit_button(
                        t("module1.btn_apply", lang),
                        type="primary",
                        width="stretch",
                        help=t("tooltip.m1_btn_apply", lang),
                    ):
                        st.session_state["eur_tl_rate"] = float(fx_in)
                        cfg["elec"] = float(elec_in)
                        cfg["costs"] = cost_inputs
                        st.rerun()

        with c_p2:
            with st.popover(
                t("module1.pop_bounds", lang),
                width="stretch",
                help=t("tooltip.m1_pop_bounds", lang),
            ):
                with st.form(key=f"m1_bounds_form_{ver}", border=False):
                    st.markdown(f"**{t('module1.controls_bounds', lang)}**")
                    bound_inputs: dict[str, tuple[float, float]] = {}
                    for code in FEEDSTOCK_ORDER:
                        col_min, col_max = st.columns(2, gap="small")
                        cur_min, cur_max = cfg["bounds"][code]
                        with col_min:
                            min_in = st.number_input(
                                t("module1.min_label", lang, name=t(f"feedstock.{code}", lang)),
                                min_value=0.0,
                                max_value=120.0,
                                value=float(cur_min),
                                step=1.0,
                                key=f"m1_f_min_{code}_{ver}",
                                help=t("tooltip.m1_slider_bounds", lang),
                            )
                        with col_max:
                            max_in = st.number_input(
                                t("module1.max_label", lang, name=t(f"feedstock.{code}", lang)),
                                min_value=0.0,
                                max_value=120.0,
                                value=float(cur_max),
                                step=1.0,
                                key=f"m1_f_max_{code}_{ver}",
                                help=t("tooltip.m1_slider_bounds", lang),
                            )
                        bound_inputs[code] = (float(min_in), float(max_in))
                    if st.form_submit_button(
                        t("module1.btn_apply", lang),
                        type="primary",
                        width="stretch",
                        help=t("tooltip.m1_btn_apply", lang),
                    ):
                        cfg["bounds"] = bound_inputs
                        st.rerun()

        with c_p3:
            with st.popover(
                t("module1.pop_reactor", lang),
                width="stretch",
                help=t("tooltip.m1_pop_reactor", lang),
            ):
                with st.form(key=f"m1_reactor_form_{ver}", border=False):
                    st.markdown(f"**{t('module1.controls_operating', lang)}**")
                    temp_in = st.slider(
                        t("module1.slider_temp", lang),
                        min_value=33.0,
                        max_value=42.0,
                        value=float(cfg["temp"]),
                        step=0.5,
                        key=f"m1_f_temp_{ver}",
                        help=t("tooltip.m1_slider_temp", lang),
                    )
                    dm_in = st.slider(
                        t("module1.slider_max_dm", lang),
                        min_value=12.0,
                        max_value=15.0,
                        value=float(cfg["max_dm"]),
                        step=0.5,
                        key=f"m1_f_dm_{ver}",
                        help=t("tooltip.m1_slider_dm", lang),
                    )
                    olr_in = st.slider(
                        t("module1.slider_max_olr", lang),
                        min_value=3.0,
                        max_value=5.0,
                        value=float(cfg["max_olr"]),
                        step=0.1,
                        key=f"m1_f_olr_{ver}",
                        help=t("tooltip.m1_slider_olr", lang),
                    )
                    if st.form_submit_button(
                        t("module1.btn_apply", lang),
                        type="primary",
                        width="stretch",
                        help=t("tooltip.m1_btn_apply", lang),
                    ):
                        cfg["temp"] = float(temp_in)
                        cfg["max_dm"] = float(dm_in)
                        cfg["max_olr"] = float(olr_in)
                        st.rerun()

        with c_reset:
            st.button(
                t("module1.btn_reset", lang),
                key="m1_reset_btn",
                on_click=_on_reset_click,
                help=t("tooltip.m1_reset", lang),
                width="stretch",
            )

        costs_tl = {code: float(cfg["costs"][code]) for code in FEEDSTOCK_ORDER}
        min_bounds = {code: float(cfg["bounds"][code][0]) for code in FEEDSTOCK_ORDER}
        max_bounds = {code: float(cfg["bounds"][code][1]) for code in FEEDSTOCK_ORDER}
        target_temp = float(cfg["temp"])
        elec_price = float(cfg["elec"])
        max_dm_pct_ui = float(cfg["max_dm"])
        max_olr = float(cfg["max_olr"])

        inputs = OptimizationInputs(
            costs_tl_per_ton=costs_tl,
            min_tons_day=min_bounds,
            max_tons_day=max_bounds,
            target_temperature_c=target_temp,
            electricity_price_tl_per_kwh=elec_price,
            max_dm_pct=max_dm_pct_ui / 100.0,
            max_olr=max_olr,
        )
        result = optimize_ration(inputs=inputs, predictor=predictor)
        r2_val = predictor.metrics_.r2_score if predictor.metrics_ is not None else 0.0

        with c_status:
            if result.status == "optimal":
                pill_text = escape(t("module1.status_optimal", lang, r2=r2_val))
                st.html(
                    f'<div style="display:flex; justify-content:flex-end; padding-bottom:0.35rem;">'
                    f'<span class="hmi-pill hmi-pill--ok">{pill_text}</span></div>'
                )
            else:
                pill_text = escape(t("module1.status_infeasible", lang))
                st.html(
                    f'<div style="display:flex; justify-content:flex-end; padding-bottom:0.35rem;">'
                    f'<span class="hmi-pill hmi-pill--crit">{pill_text}</span></div>'
                )

    if result.status != "optimal" or result.optimized is None:
        reason_code = result.infeasibility_reason_code or "combined_constraints_infeasible"
        st.error(
            t(f"infeasible.{reason_code}", lang),
            title=t("infeasible.banner_title", lang),
        )
        return

    # 2. Top Row: 4 Low-Profile KPI Cards
    _render_kpi_cards(lang, result, max_dm_pct_ui, max_olr, display_currency, fx_rate)

    # 3. Bottom Row: 2 Equal Side-by-Side Focus Cards
    base = result.baseline
    opt = result.optimized
    col_left, col_right = st.columns(2, gap="medium")

    with col_left:
        with st.container(border=True):
            h_left, h_toggle = st.columns([1.35, 1.0], vertical_alignment="center")
            with h_left:
                tip_left = render_tooltip_icon(t("tooltip.m1_card_recipe", lang), align="left")
                st.html(
                    f'<div class="hmi-card-title-row">'
                    f'<h3 class="hmi-card-title">{escape(t("module1.card_left_title", lang))}</h3>'
                    f"{tip_left}</div>"
                )
            with h_toggle:
                view_key = f"m1_left_view_mode_{lang}"
                view_mode = str(
                    st.segmented_control(
                        t("module1.view_toggle_aria", lang),
                        options=["chart", "table"],
                        default=str(st.session_state["m1_left_view"]),
                        required=True,
                        format_func=lambda v: t(f"module1.view_{v}", lang),
                        label_visibility="collapsed",
                        key=view_key,
                        on_change=_on_view_mode_change,
                        args=(view_key,),
                        help=t("tooltip.m1_view_toggle", lang),
                        width="stretch",
                    )
                )

            if view_mode == "chart":
                st.plotly_chart(
                    _build_horizontal_ration_chart(lang, base.ration, opt.ration),
                    width="stretch",
                    theme=None,
                    config=PLOTLY_CONFIG,
                    alt=t("module1.alt_ration_chart", lang),
                )
            else:
                unit_dec = 2 if display_currency == "EUR" else 0
                recipe_rows = []
                for code in FEEDSTOCK_ORDER:
                    b_val = base.ration[code]
                    o_val = opt.ration[code]
                    unit_c = convert_from_tl(costs_tl[code], display_currency, fx_rate)
                    daily_c = convert_from_tl(o_val * costs_tl[code], display_currency, fx_rate)
                    recipe_rows.append(
                        {
                            t("module1.col_feedstock", lang): t(f"feedstock.{code}", lang),
                            t("module1.col_base_tons", lang): round(b_val, 2),
                            t("module1.col_opt_tons", lang): round(o_val, 2),
                            t("module1.col_delta_tons", lang): f"{o_val - b_val:+.2f}",
                            t("module1.col_unit_cost", lang, curr=curr_code): f"{unit_c:,.{unit_dec}f}",
                            t("module1.col_daily_cost", lang, curr=curr_code): f"{daily_c:,.0f}",
                        }
                    )
                st.dataframe(
                    pd.DataFrame(recipe_rows),
                    width="stretch",
                    hide_index=True,
                    alt=t("module1.alt_ration_table", lang),
                )

    with col_right:
        with st.container(border=True):
            tip_right = render_tooltip_icon(
                t("tooltip.m1_card_profit_constraints", lang), align="right"
            )
            st.html(
                f'<div class="hmi-card-title-row">'
                f'<h3 class="hmi-card-title">{escape(t("module1.card_right_title", lang))}</h3>'
                f"{tip_right}</div>"
            )
            sub_wf, sub_con, sub_audit = st.tabs(
                [
                    t("module1.subtab_waterfall", lang),
                    t("module1.subtab_constraints", lang),
                    t("module1.subtab_audit", lang),
                ]
            )

            with sub_wf:
                st.plotly_chart(
                    _build_financial_waterfall(lang, result, display_currency, fx_rate),
                    width="stretch",
                    theme=None,
                    config=PLOTLY_CONFIG,
                    alt=t("module1.alt_waterfall_chart", lang),
                )

            with sub_con:
                _render_constraint_bars(lang, result, max_dm_pct_ui, max_olr)

            with sub_audit:
                base_ml_prof = convert_from_tl(base.net_daily_profit_tl, display_currency, fx_rate)
                opt_ml_prof = convert_from_tl(opt.net_daily_profit_tl, display_currency, fx_rate)
                base_lp_prof = convert_from_tl(base.lp_net_daily_profit_tl, display_currency, fx_rate)
                opt_lp_prof = convert_from_tl(opt.lp_net_daily_profit_tl, display_currency, fx_rate)
                audit_rows = [
                    {
                        t("module1.table_col_metric", lang): t("module1.row_lp_methane", lang),
                        t("module1.table_col_baseline", lang): f"{base.lp_methane_nm3:,.0f}",
                        t("module1.table_col_optimized", lang): f"{opt.lp_methane_nm3:,.0f}",
                        t("module1.table_col_delta", lang): f"{opt.lp_methane_nm3 - base.lp_methane_nm3:+,.0f}",
                    },
                    {
                        t("module1.table_col_metric", lang): t("module1.row_ml_methane", lang),
                        t("module1.table_col_baseline", lang): f"{base.ml_methane_nm3:,.0f}",
                        t("module1.table_col_optimized", lang): f"{opt.ml_methane_nm3:,.0f}",
                        t("module1.table_col_delta", lang): f"{opt.ml_methane_nm3 - base.ml_methane_nm3:+,.0f}",
                    },
                    {
                        t("module1.table_col_metric", lang): t("module1.row_lp_ml_gap", lang),
                        t("module1.table_col_baseline", lang): f"{base.lp_vs_ml_delta_pct:+.2f}%",
                        t("module1.table_col_optimized", lang): f"{opt.lp_vs_ml_delta_pct:+.2f}%",
                        t("module1.table_col_delta", lang): "-",
                    },
                    {
                        t("module1.table_col_metric", lang): t("module1.row_elec_kwh", lang),
                        t("module1.table_col_baseline", lang): f"{base.electricity_kwh_day:,.0f}",
                        t("module1.table_col_optimized", lang): f"{opt.electricity_kwh_day:,.0f}",
                        t("module1.table_col_delta", lang): f"{opt.electricity_kwh_day - base.electricity_kwh_day:+,.0f}",
                    },
                    {
                        t("module1.table_col_metric", lang): t("module1.row_ml_profit", lang, curr=curr_code),
                        t("module1.table_col_baseline", lang): f"{base_ml_prof:,.0f}",
                        t("module1.table_col_optimized", lang): f"{opt_ml_prof:,.0f}",
                        t("module1.table_col_delta", lang): f"{opt_ml_prof - base_ml_prof:+,.0f}",
                    },
                    {
                        t("module1.table_col_metric", lang): t("module1.row_lp_profit", lang, curr=curr_code),
                        t("module1.table_col_baseline", lang): f"{base_lp_prof:,.0f}",
                        t("module1.table_col_optimized", lang): f"{opt_lp_prof:,.0f}",
                        t("module1.table_col_delta", lang): f"{opt_lp_prof - base_lp_prof:+,.0f}",
                    },
                ]
                st.dataframe(
                    pd.DataFrame(audit_rows),
                    width="stretch",
                    hide_index=True,
                    alt=t("module1.alt_audit_table", lang),
                )
                tip_gap = render_tooltip_icon(t("tooltip.m1_lp_ml_gap", lang), align="left")
                tip_alpha = render_tooltip_icon(t("tooltip.m1_temp_alpha", lang), align="right")
                mae_val = predictor.metrics_.mae_nm3 if predictor.metrics_ is not None else 0.0
                st.html(
                    f"""
                    <div class="hmi-audit-chips">
                        <span class="hmi-audit-chip">
                            <span>{escape(t("module1.audit_gap_label", lang))}:</span>
                            <strong class="hmi-mono">{opt.lp_vs_ml_delta_pct:+.2f}%</strong>
                            {tip_gap}
                        </span>
                        <span class="hmi-audit-chip">
                            <span>{escape(t("module1.audit_alpha_label", lang))}:</span>
                            <strong class="hmi-mono">{result.temperature_correction_factor:.3f}</strong>
                            {tip_alpha}
                        </span>
                    </div>
                    """
                )
                st.caption(t("module1.audit_footer", lang, r2=r2_val, mae=mae_val))
