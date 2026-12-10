"""ISA-101 HMI view for Module 2: Alarm-First Telemetry & Early Warning Panel."""

from __future__ import annotations

from collections.abc import Callable
from html import escape

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.data.constants import TELEMETRY_SCENARIOS
from src.models.anomaly_detector import (
    DigesterEarlyWarningEngine,
    EarlyWarningAssessment,
)
from src.ui.i18n import t
from src.ui.styles import (
    ACCENT_PETROL,
    NEUTRAL_SLATE,
    PLOTLY_CONFIG,
    STATUS_CRITICAL,
    STATUS_OK,
    STATUS_WARNING,
    apply_isa101_layout,
    build_inline_sparkline_svg,
    render_tooltip_icon,
)


def _add_window_alarm_markers(
    fig: go.Figure,
    full_df: pd.DataFrame,
    window_df: pd.DataFrame,
    first_warning_hour: int | None,
    first_critical_hour: int | None,
) -> None:
    """Draw vertical dashed warning/critical lines if inside visible time window."""
    if window_df.empty:
        return
    min_ts = window_df["timestamp"].iloc[0]
    max_ts = window_df["timestamp"].iloc[-1]

    if first_warning_hour is not None and 0 <= first_warning_hour < len(full_df):
        warn_ts = full_df["timestamp"].iloc[first_warning_hour]
        if min_ts <= warn_ts <= max_ts:
            fig.add_vline(x=warn_ts, line_dash="dash", line_color=STATUS_WARNING, line_width=1.6)

    if first_critical_hour is not None and 0 <= first_critical_hour < len(full_df):
        crit_ts = full_df["timestamp"].iloc[first_critical_hour]
        if min_ts <= crit_ts <= max_ts:
            fig.add_vline(x=crit_ts, line_dash="dash", line_color=STATUS_CRITICAL, line_width=1.6)


def _build_combined_telemetry_chart(
    lang: str,
    full_df: pd.DataFrame,
    window_df: pd.DataFrame,
    assessment: EarlyWarningAssessment,
) -> go.Figure:
    """Dual-axis pH & FOS/TAC chart with mesophilic stability band."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    ts = window_df["timestamp"]

    fig.add_hrect(
        y0=6.8,
        y1=7.4,
        fillcolor="rgba(5, 150, 105, 0.08)",
        line_width=0,
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=window_df["ph"],
            name=t("module2.axis_ph", lang),
            line=dict(color=ACCENT_PETROL, width=2.2),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=window_df["fos_tac"],
            name=t("module2.axis_fostac", lang),
            line=dict(color=STATUS_WARNING, width=1.8),
        ),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=window_df["fostac_rolling_12h"],
            name=t("module2.legend_fostac_roll", lang),
            line=dict(color="#92400E", width=2.0, dash="dot"),
        ),
        secondary_y=True,
    )
    fig.add_hline(y=0.40, line_dash="dot", line_color=STATUS_WARNING, secondary_y=True)

    _add_window_alarm_markers(
        fig,
        full_df,
        window_df,
        assessment.first_warning_hour,
        assessment.first_critical_hour,
    )

    apply_isa101_layout(fig, height=345, margin=dict(l=28, r=28, t=24, b=54))
    fig.update_yaxes(
        title_text=t("module2.axis_ph", lang),
        automargin=True,
        title_standoff=14,
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text=t("module2.axis_fostac", lang),
        automargin=True,
        title_standoff=14,
        showgrid=False,
        secondary_y=True,
    )
    return fig


def _build_evidence_chart(
    lang: str,
    window_df: pd.DataFrame,
) -> go.Figure:
    """Normalized deviation chart proving acidosis vs. isolated pH probe drift."""
    ts = window_df["timestamp"]
    ph_z = (window_df["ph"] - 7.12) / 0.15
    fostac_z = (window_df["fos_tac"] - 0.28) / 0.06
    ch4_z = (window_df["ch4_pct"] - 56.5) / 2.0

    fig = go.Figure()
    fig.add_hrect(y0=-2.0, y1=2.0, fillcolor="rgba(5, 150, 105, 0.08)", line_width=0)
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=ph_z,
            name=t("module2.axis_ph", lang),
            line=dict(color=ACCENT_PETROL, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=fostac_z,
            name=t("module2.axis_fostac", lang),
            line=dict(color=STATUS_WARNING, width=2.2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=ch4_z,
            name=t("module2.axis_ch4", lang),
            line=dict(color=STATUS_OK, width=2.2),
        )
    )
    apply_isa101_layout(fig, height=270)
    fig.update_yaxes(title_text=t("module2.axis_zscore", lang))
    return fig


def _build_thermal_gas_chart(
    lang: str,
    full_df: pd.DataFrame,
    window_df: pd.DataFrame,
    assessment: EarlyWarningAssessment,
) -> go.Figure:
    """Dual-axis temperature (37-40 C band) and methane % chart."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    ts = window_df["timestamp"]

    fig.add_hrect(
        y0=37.0,
        y1=40.0,
        fillcolor="rgba(5, 150, 105, 0.08)",
        line_width=0,
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=window_df["temperature_c"],
            name=t("module2.axis_temp", lang),
            line=dict(color=STATUS_WARNING, width=2.1),
            customdata=window_df["pressure_mbar"],
            hovertemplate="%{y:.2f} °C · %{customdata:.1f} mbar",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=ts,
            y=window_df["ch4_pct"],
            name=t("module2.axis_ch4", lang),
            line=dict(color=STATUS_OK, width=2.1),
        ),
        secondary_y=True,
    )

    _add_window_alarm_markers(
        fig,
        full_df,
        window_df,
        assessment.first_warning_hour,
        assessment.first_critical_hour,
    )
    apply_isa101_layout(fig, height=345, margin=dict(l=28, r=28, t=24, b=54))
    fig.update_yaxes(
        title_text=t("module2.axis_temp", lang),
        automargin=True,
        title_standoff=14,
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text=t("module2.axis_ch4", lang),
        automargin=True,
        title_standoff=14,
        showgrid=False,
        secondary_y=True,
    )
    return fig


def _build_anomaly_score_chart(lang: str, window_df: pd.DataFrame) -> go.Figure:
    """IsolationForest multivariate anomaly score timeline."""
    anomalies = window_df[window_df["is_ml_anomaly"]]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=window_df["timestamp"],
            y=window_df["anomaly_score"],
            mode="lines",
            name=t("module2.legend_score", lang),
            line=dict(color=NEUTRAL_SLATE, width=2.0),
        )
    )
    if not anomalies.empty:
        fig.add_trace(
            go.Scatter(
                x=anomalies["timestamp"],
                y=anomalies["anomaly_score"],
                mode="markers",
                name=t("module2.legend_ml_anom", lang),
                marker=dict(color=STATUS_CRITICAL, size=6.5),
            )
        )
    fig.add_hline(y=0.0, line_dash="dash", line_color=STATUS_CRITICAL)
    apply_isa101_layout(fig, height=320)
    fig.update_yaxes(title_text=t("module2.axis_score", lang))
    return fig


def _render_sensor_sparkline_cards(
    lang: str,
    window_df: pd.DataFrame,
    latest: dict[str, float],
) -> None:
    """Render 4 compact ISA-101 sensor cards with SVG sparklines and 3-part tooltips."""
    temp_val = latest["temperature_c"]
    ph_val = latest["ph"]
    ch4_val = latest["ch4_pct"]
    fostac_val = latest["fos_tac"]

    temp_delta = latest["temp_slope_6h"] * 6.0
    ph_delta = latest["ph_delta_6h"]
    ch4_delta = -latest["ch4_drop_rate_6h"] * 6.0
    fostac_delta = float(
        window_df["fos_tac"].iloc[-1] - window_df["fos_tac"].iloc[max(len(window_df) - 7, 0)]
    )

    cards = [
        {
            "title": t("module2.kpi_temp", lang),
            "range": t("module2.range_temp", lang),
            "tooltip": t("tooltip.m2_sensor_temp", lang),
            "align": "left",
            "value": f"{temp_val:.2f} °C",
            "delta": f"{temp_delta:+.2f} °C (6h)",
            "ok": 37.0 <= temp_val <= 40.0,
            "critical": temp_val < 35.5,
            "series": window_df["temperature_c"].tolist(),
            "safe_low": 37.0,
            "safe_high": 40.0,
        },
        {
            "title": t("module2.kpi_ph", lang),
            "range": t("module2.range_ph", lang),
            "tooltip": t("tooltip.m2_sensor_ph", lang),
            "align": "center",
            "value": f"{ph_val:.3f}",
            "delta": f"{ph_delta:+.3f} (6h)",
            "ok": 6.8 <= ph_val <= 7.4,
            "critical": ph_val < 6.65,
            "series": window_df["ph"].tolist(),
            "safe_low": 6.8,
            "safe_high": 7.4,
        },
        {
            "title": t("module2.kpi_ch4", lang),
            "range": t("module2.range_ch4", lang),
            "tooltip": t("tooltip.m2_sensor_ch4", lang),
            "align": "center",
            "value": f"{ch4_val:.2f}%",
            "delta": f"{ch4_delta:+.2f}% (6h)",
            "ok": ch4_val >= 53.0,
            "critical": ch4_val < 50.0,
            "series": window_df["ch4_pct"].tolist(),
            "safe_low": 53.0,
            "safe_high": 60.0,
        },
        {
            "title": t("module2.kpi_fostac", lang),
            "range": t("module2.range_fostac", lang),
            "tooltip": t("tooltip.m2_sensor_fostac", lang),
            "align": "right",
            "value": f"{fostac_val:.3f}",
            "delta": f"{fostac_delta:+.3f} (6h)",
            "ok": 0.20 <= fostac_val <= 0.40,
            "critical": fostac_val >= 0.48,
            "series": window_df["fos_tac"].tolist(),
            "safe_low": 0.20,
            "safe_high": 0.40,
        },
    ]

    cols = st.columns(4, gap="small")
    for col, card in zip(cols, cards):
        if card["ok"]:
            line_color = NEUTRAL_SLATE
            pill_cls = "hmi-pill--ok"
            status_txt = t("module2.sensor_status_ok", lang)
        elif card["critical"]:
            line_color = STATUS_CRITICAL
            pill_cls = "hmi-pill--crit"
            status_txt = t("module2.sensor_status_out", lang)
        else:
            line_color = STATUS_WARNING
            pill_cls = "hmi-pill--warn"
            status_txt = t("module2.sensor_status_out", lang)

        svg = build_inline_sparkline_svg(
            card["series"],
            color=line_color,
            safe_low=card["safe_low"],
            safe_high=card["safe_high"],
        )
        tip_html = render_tooltip_icon(str(card["tooltip"]), align=str(card["align"]))
        with col:
            st.html(
                f"""
                <div class="hmi-sensor">
                    <div class="hmi-sensor-top">
                        <span class="hmi-sensor-name-wrap">
                            <span class="hmi-sensor-name">{escape(str(card["title"]))}</span>
                            {tip_html}
                        </span>
                        <span class="hmi-sensor-range">{escape(str(card["range"]))}</span>
                    </div>
                    <div class="hmi-sensor-mid">
                        <span class="hmi-sensor-val">{escape(str(card["value"]))}</span>
                        <span class="hmi-sensor-delta">{escape(str(card["delta"]))}</span>
                    </div>
                    {svg}
                    <div class="hmi-sensor-foot">
                        <span class="hmi-pill {pill_cls}">{escape(status_txt)}</span>
                    </div>
                </div>
                """
            )


def _on_scenario_change(widget_key: str) -> None:
    st.session_state["m2_scenario"] = str(st.session_state[widget_key])


def _on_window_change(widget_key: str) -> None:
    st.session_state["m2_window_val"] = int(st.session_state[widget_key])


def render_module2(
    lang: str,
    engine: DigesterEarlyWarningEngine,
    telemetry_loader: Callable[[str], pd.DataFrame],
) -> None:
    """Render alarm-first ISA-101 telemetry and early warning panel."""
    if "m2_scenario" not in st.session_state:
        st.session_state["m2_scenario"] = TELEMETRY_SCENARIOS[0]
    if "m2_window_val" not in st.session_state:
        st.session_state["m2_window_val"] = 168

    # 1. Single-row Telemetry Command Strip
    with st.container(border=True):
        c_scen, c_win, c_rules = st.columns([1.85, 1.45, 1.1], gap="small", vertical_alignment="bottom")

        with c_scen:
            scen_key = f"m2_scenario_select_{lang}"
            current_scen = str(st.session_state["m2_scenario"])
            scenario = str(
                st.selectbox(
                    t("module2.scenario_label", lang),
                    options=list(TELEMETRY_SCENARIOS),
                    index=list(TELEMETRY_SCENARIOS).index(current_scen),
                    format_func=lambda code: t(f"scenario.{code}", lang),
                    key=scen_key,
                    on_change=_on_scenario_change,
                    args=(scen_key,),
                    help=t("tooltip.m2_scenario", lang),
                )
            )

        with c_win:
            win_key = f"m2_window_hours_{lang}"
            window_hours = int(
                st.segmented_control(
                    t("module2.window_label", lang),
                    options=[48, 96, 168],
                    default=int(st.session_state["m2_window_val"]),
                    required=True,
                    format_func=lambda h: t(f"module2.window_{h}", lang),
                    key=win_key,
                    on_change=_on_window_change,
                    args=(win_key,),
                    help=t("tooltip.m2_window", lang),
                    width="stretch",
                )
            )

        with c_rules:
            with st.popover(
                t("module2.pop_rules", lang),
                width="stretch",
                help=t("tooltip.m2_rules_pop", lang),
            ):
                st.markdown(t("module2.rules_table_intro", lang))
                rules_df = pd.DataFrame(
                    [
                        {
                            t("module2.evidence_col_signal", lang): t("scenario.acidosis_onset", lang),
                            "pH": "↓ (≤ 6.75)",
                            "FOS/TAC": "↑ (≥ 0.40 / 0.50)",
                            "CH₄%": "↓ (≤ 53%)",
                            t("module2.evidence_col_verdict", lang): t("risk.critical", lang),
                        },
                        {
                            t("module2.evidence_col_signal", lang): t("scenario.ph_sensor_drift", lang),
                            "pH": "↓ (≤ 6.80)",
                            "FOS/TAC": "≈ (0.28 < 0.36)",
                            "CH₄%": "≈ (≥ 54%)",
                            t("module2.evidence_col_verdict", lang): t("module2.drift_callout", lang),
                        },
                        {
                            t("module2.evidence_col_signal", lang): t("scenario.heater_failure", lang),
                            "pH": "≈ / ↓",
                            "FOS/TAC": "↑ (0.37)",
                            "CH₄%": "↓ (51.5%)",
                            t("module2.evidence_col_verdict", lang): "T < 37.0 / 35.5 °C",
                        },
                    ]
                )
                st.dataframe(
                    rules_df,
                    width="stretch",
                    hide_index=True,
                    alt=t("module2.alt_rules_table", lang),
                )

    telemetry_df = telemetry_loader(scenario)
    assessment = engine.assess(telemetry_df)
    full_df = assessment.enriched_telemetry
    window_df = full_df.tail(int(window_hours)).copy()

    # 2. Full-Width Top Status & Action Strip (4px left color indicator)
    risk_level = assessment.risk_level
    diag_code = assessment.diagnosis_code
    banner_mod = (
        "hmi-banner--critical"
        if risk_level == "critical"
        else ("hmi-banner--warning" if risk_level == "warning" else "")
    )
    pill_cls = (
        "hmi-pill--crit"
        if risk_level == "critical"
        else ("hmi-pill--warn" if risk_level == "warning" else "hmi-pill--ok")
    )
    risk_symbol = "■" if risk_level == "critical" else ("▲" if risk_level == "warning" else "✓")
    risk_label = t(f"risk.{risk_level}", lang)

    if assessment.first_warning_hour is not None and assessment.first_critical_hour is not None:
        lead_hours = max(assessment.first_critical_hour - assessment.first_warning_hour, 0)
        lead_chip = t(
            "module2.lead_time_chip",
            lang,
            warn=assessment.first_warning_hour,
            lead=lead_hours,
        )
    elif assessment.first_warning_hour is not None:
        lead_chip = t("module2.first_warn_only_chip", lang, warn=assessment.first_warning_hour)
    else:
        lead_chip = t("module2.normal_chip", lang, cnt=assessment.ml_anomaly_count)

    drift_html = ""
    if diag_code == "ph_sensor_drift":
        drift_html = (
            f'<span class="hmi-pill hmi-pill--petrol">'
            f'✓ {escape(t("module2.drift_callout", lang))}</span>'
        )

    tip_banner = render_tooltip_icon(t("tooltip.m2_status_banner", lang), align="left")
    with st.container(border=True):
        b_left, b_right = st.columns([2.9, 1.35], gap="medium", vertical_alignment="center")
        with b_left:
            st.html(
                f"""
                <div class="hmi-banner {banner_mod}">
                    <div style="display:flex; flex-wrap:wrap; gap:0.4rem; align-items:center;">
                        <span class="hmi-pill {pill_cls}">{risk_symbol} {escape(risk_label)}</span>
                        <span class="hmi-pill hmi-pill--neutral">{escape(lead_chip)}</span>
                        {drift_html}
                    </div>
                    <div class="hmi-banner-title">
                        <span>{escape(t(f"diagnosis.{diag_code}.title", lang))}</span>
                        {tip_banner}
                    </div>
                    <p class="hmi-banner-desc">{escape(t(f"diagnosis.{diag_code}.desc", lang))}</p>
                </div>
                """
            )

        with b_right:
            first_action = t(f"action.{assessment.action_codes[0]}", lang)
            st.caption(f"**{t('module2.primary_action_label', lang)}:** {first_action}")
            with st.popover(
                t("module2.action_popover_btn", lang, count=len(assessment.action_codes)),
                width="stretch",
                help=t("tooltip.m2_actions_pop", lang),
            ):
                st.markdown(f"**{t('module2.action_card_title', lang)}**")
                for idx, code in enumerate(assessment.action_codes, start=1):
                    st.markdown(f"{idx}. {t(f'action.{code}', lang)}")

    # 3. Middle Row: 4 Compact Sensor Cards with Inline SVG Sparklines
    _render_sensor_sparkline_cards(lang, window_df, assessment.latest_metrics)

    # 4. Bottom Focus Card: Single Wide Chart Area with 4 Inner Tabs
    latest = assessment.latest_metrics
    with st.container(border=True):
        tip_chart = render_tooltip_icon(t("tooltip.m2_chart_card", lang), align="left")
        st.html(
            f'<div class="hmi-card-title-row">'
            f'<h3 class="hmi-card-title">{escape(t("module2.chart_card_title", lang))}</h3>'
            f"{tip_chart}</div>"
        )
        tab_comb, tab_evid, tab_therm, tab_ml = st.tabs(
            [
                t("module2.subtab_combined", lang),
                t("module2.subtab_evidence", lang),
                t("module2.subtab_thermal_gas", lang),
                t("module2.subtab_ml_score", lang),
            ]
        )

        with tab_comb:
            st.plotly_chart(
                _build_combined_telemetry_chart(lang, full_df, window_df, assessment),
                width="stretch",
                theme=None,
                config=PLOTLY_CONFIG,
                alt=t("module2.alt_combined_chart", lang),
            )

        with tab_evid:
            st.plotly_chart(
                _build_evidence_chart(lang, window_df),
                width="stretch",
                theme=None,
                config=PLOTLY_CONFIG,
                alt=t("module2.alt_evidence_chart", lang),
            )
            ph_trend = (
                t("module2.evidence_falling", lang)
                if latest["ph_delta_6h"] <= -0.08
                else t("module2.evidence_stable", lang)
            )
            fostac_trend = (
                t("module2.evidence_rising", lang)
                if latest["fostac_rolling_12h"] >= 0.36
                else t("module2.evidence_stable", lang)
            )
            ch4_trend = (
                t("module2.evidence_falling", lang)
                if latest["ch4_drop_rate_6h"] >= 0.10 or latest["ch4_pct"] < 54.0
                else t("module2.evidence_stable", lang)
            )
            evidence_df = pd.DataFrame(
                [
                    {
                        t("module2.evidence_col_signal", lang): t("module2.axis_ph", lang),
                        t("module2.evidence_col_latest", lang): f"{latest['ph']:.3f}",
                        t("module2.evidence_col_trend", lang): ph_trend,
                        t("module2.evidence_col_verdict", lang): t("module2.range_ph", lang),
                    },
                    {
                        t("module2.evidence_col_signal", lang): t("module2.axis_fostac", lang),
                        t("module2.evidence_col_latest", lang): f"{latest['fos_tac']:.3f}",
                        t("module2.evidence_col_trend", lang): fostac_trend,
                        t("module2.evidence_col_verdict", lang): t("module2.range_fostac", lang),
                    },
                    {
                        t("module2.evidence_col_signal", lang): t("module2.axis_ch4", lang),
                        t("module2.evidence_col_latest", lang): f"{latest['ch4_pct']:.2f}%",
                        t("module2.evidence_col_trend", lang): ch4_trend,
                        t("module2.evidence_col_verdict", lang): t("module2.range_ch4", lang),
                    },
                ]
            )
            st.dataframe(
                evidence_df,
                width="stretch",
                hide_index=True,
                alt=t("module2.alt_rules_table", lang),
            )

        with tab_therm:
            st.plotly_chart(
                _build_thermal_gas_chart(lang, full_df, window_df, assessment),
                width="stretch",
                theme=None,
                config=PLOTLY_CONFIG,
                alt=t("module2.alt_thermal_chart", lang),
            )

        with tab_ml:
            st.plotly_chart(
                _build_anomaly_score_chart(lang, window_df),
                width="stretch",
                theme=None,
                config=PLOTLY_CONFIG,
                alt=t("module2.alt_anomaly_chart", lang),
            )
            st.caption(t("module2.training_badge", lang))
