"""ISA-101 High-Performance HMI design system, CSS tokens, tooltips, and Plotly theme."""

from __future__ import annotations

from collections.abc import Sequence
from html import escape

import plotly.graph_objects as go
import streamlit as st

BG_CANVAS: str = "#F4F5F7"
BG_CARD: str = "#FFFFFF"
BORDER_SUBTLE: str = "#E2E8F0"
GRID_SUBTLE: str = "#EEF2F6"
TEXT_PRIMARY: str = "#1E293B"
TEXT_HEADING: str = "#0F172A"
TEXT_MUTED: str = "#64748B"
ACCENT_PETROL: str = "#0E7490"
ACCENT_PETROL_BG: str = "#F0F9FF"
STATUS_OK: str = "#059669"
STATUS_WARNING: str = "#D97706"
STATUS_CRITICAL: str = "#DC2626"
NEUTRAL_SLATE: str = "#475569"
NEUTRAL_BAR: str = "#94A3B8"

PLOTLY_CONFIG: dict[str, object] = {
    "displayModeBar": False,
    "responsive": True,
}


def inject_isa101_styles() -> None:
    """Inject calm industrial HMI typography, petrol accents, card nav, and tooltips."""
    st.html(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {
                --hmi-bg: #F4F5F7;
                --hmi-card: #FFFFFF;
                --hmi-border: #E2E8F0;
                --hmi-text: #1E293B;
                --hmi-heading: #0F172A;
                --hmi-muted: #64748B;
                --hmi-petrol: #0E7490;
                --hmi-petrol-soft: #F0F9FF;
                --hmi-ok: #059669;
                --hmi-warn: #D97706;
                --hmi-crit: #DC2626;
                --primary-color: #0E7490;
            }

            html, body, .stApp {
                background-color: var(--hmi-bg) !important;
                color: var(--hmi-text);
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            /* Remove default sidebar shell & top decoration strip for clean HMI canvas */
            [data-testid="stSidebar"],
            [data-testid="collapsedControl"],
            [data-testid="stSidebarCollapsedControl"],
            [data-testid="stDecoration"],
            [data-testid="stToolbar"] {
                display: none !important;
            }

            header[data-testid="stHeader"] {
                background: transparent !important;
                height: 0.25rem !important;
                min-height: 0.25rem !important;
            }

            .main .block-container {
                padding-top: 0.9rem !important;
                padding-bottom: 1.5rem !important;
                max-width: 1440px;
                overflow: visible !important;
            }

            /* Preserve Material Symbols icon font globally */
            [data-testid="stIconMaterial"],
            .material-symbols-rounded {
                font-family: "Material Symbols Rounded" !important;
            }

            /* Preserve clear petrol keyboard focus outlines */
            *:focus-visible {
                outline: 2px solid var(--hmi-petrol) !important;
                outline-offset: 2px !important;
            }

            /* Strip all default Streamlit red accents -> Industrial Petrol (#0E7490) */
            .stTabs [data-baseweb="tab-list"] {
                gap: 1.25rem;
                border-bottom: 1px solid var(--hmi-border);
                padding-bottom: 0;
                margin-bottom: 0.65rem;
            }
            .stTabs [data-baseweb="tab"] {
                font-family: 'Inter', sans-serif;
                font-weight: 600;
                font-size: 0.9rem;
                color: var(--hmi-muted);
                padding: 0.45rem 0.2rem 0.6rem 0.2rem;
            }
            .stTabs [data-baseweb="tab"]:hover {
                color: var(--hmi-petrol) !important;
            }
            .stTabs [aria-selected="true"] {
                color: var(--hmi-petrol) !important;
            }
            .stTabs [data-baseweb="tab-highlight"] {
                background-color: var(--hmi-petrol) !important;
                height: 2.5px !important;
            }

            /* Sliders & Popovers -> clean padding without distorting BaseWeb thumb geometry */
            [data-testid="stSlider"] [data-testid="stThumbValue"] {
                color: var(--hmi-petrol) !important;
                font-family: 'IBM Plex Mono', monospace !important;
            }
            [data-testid="stPopoverBody"] {
                min-width: 360px !important;
                padding: 16px 18px !important;
            }
            [data-testid="stPopoverBody"] [data-testid="stSlider"] {
                padding-top: 6px !important;
                padding-bottom: 4px !important;
            }
            [data-testid="stFormSubmitButton"] button[kind="primary"] {
                background-color: var(--hmi-petrol) !important;
                border-color: var(--hmi-petrol) !important;
                color: #FFFFFF !important;
                font-weight: 600 !important;
            }
            [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
                background-color: #0C5F75 !important;
                border-color: #0C5F75 !important;
            }

            /* Segmented controls (EN|TR, Chart|Table, 48|96|168) -> Petrol active */
            [data-testid="stSegmentedControl"] button[aria-checked="true"],
            [data-testid="stSegmentedControl"] button[aria-pressed="true"],
            [data-testid="stSegmentedControl"] [data-baseweb="button"][aria-selected="true"] {
                background-color: var(--hmi-petrol) !important;
                color: #FFFFFF !important;
                border-color: var(--hmi-petrol) !important;
                font-weight: 600 !important;
            }
            [data-testid="stSegmentedControl"] button:hover {
                border-color: var(--hmi-petrol) !important;
                color: var(--hmi-petrol);
            }

            /* Secondary buttons & popovers hover -> Petrol */
            [data-testid="stPopover"] > button:hover,
            [data-testid="stBaseButton-secondary"]:hover {
                border-color: var(--hmi-petrol) !important;
                color: var(--hmi-petrol) !important;
                background-color: var(--hmi-petrol-soft) !important;
            }

            /* Native bordered containers styled as crisp ISA-101 cards with overflow visible for tooltips */
            [data-testid="stVerticalBlockBorderWrapper"] {
                background-color: var(--hmi-card) !important;
                border: 1px solid var(--hmi-border) !important;
                border-radius: 10px !important;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
                overflow: visible !important;
            }
            [data-testid="stVerticalBlockBorderWrapper"] > div {
                overflow: visible !important;
            }
            [data-testid="column"],
            [data-testid="stHorizontalBlock"],
            [data-testid="stHtml"] {
                overflow: visible !important;
            }

            /* Authoritative Header Hierarchy */
            .hmi-title {
                font-family: 'Inter', sans-serif;
                font-size: 2.35rem;
                font-weight: 800;
                letter-spacing: -0.03em;
                color: var(--hmi-heading);
                line-height: 1.12;
                margin: 0;
            }
            .hmi-subtitle {
                font-family: 'Inter', sans-serif;
                font-size: 1.12rem;
                font-weight: 500;
                color: #475569;
                margin-top: 0.3rem;
                line-height: 1.35;
            }

            /* Option B: Bold Control-Room Segment Bar Navigation */
            .st-key-nav_segment_track {
                background-color: #E2E8F0 !important;
                border: 1px solid #CBD5E1 !important;
                border-radius: 12px !important;
                padding: 5px !important;
                margin: 0.35rem 0 0.8rem 0 !important;
                box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.05) !important;
            }
            .st-key-nav_segment_track [data-testid="stHorizontalBlock"] {
                gap: 6px !important;
            }
            .st-key-nav_seg_m1 button,
            .st-key-nav_seg_m2 button {
                width: 100% !important;
                min-height: 48px !important;
                height: 48px !important;
                border-radius: 9px !important;
                padding: 0.5rem 1.25rem !important;
                justify-content: center !important;
                align-items: center !important;
                gap: 0.5rem !important;
                transition: background-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease !important;
            }
            .st-key-nav_seg_m1 button[kind="primary"],
            .st-key-nav_seg_m2 button[kind="primary"],
            .st-key-nav_seg_m1 [data-testid="stBaseButton-primary"],
            .st-key-nav_seg_m2 [data-testid="stBaseButton-primary"] {
                background-color: #FFFFFF !important;
                color: #0E7490 !important;
                border: 1px solid rgba(14, 116, 144, 0.18) !important;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08) !important;
            }
            .st-key-nav_seg_m1 button[kind="primary"] p,
            .st-key-nav_seg_m2 button[kind="primary"] p {
                color: #0E7490 !important;
                font-family: 'Inter', sans-serif !important;
                font-size: 16.5px !important;
                font-weight: 700 !important;
                margin: 0 !important;
            }
            .st-key-nav_seg_m1 button[kind="secondary"],
            .st-key-nav_seg_m2 button[kind="secondary"],
            .st-key-nav_seg_m1 [data-testid="stBaseButton-secondary"],
            .st-key-nav_seg_m2 [data-testid="stBaseButton-secondary"] {
                background-color: transparent !important;
                color: #475569 !important;
                border: 1px solid transparent !important;
                box-shadow: none !important;
            }
            .st-key-nav_seg_m1 button[kind="secondary"] p,
            .st-key-nav_seg_m2 button[kind="secondary"] p {
                color: #475569 !important;
                font-family: 'Inter', sans-serif !important;
                font-size: 16.5px !important;
                font-weight: 600 !important;
                margin: 0 !important;
            }
            .st-key-nav_seg_m1 button[kind="secondary"]:hover,
            .st-key-nav_seg_m2 button[kind="secondary"]:hover,
            .st-key-nav_seg_m1 [data-testid="stBaseButton-secondary"]:hover,
            .st-key-nav_seg_m2 [data-testid="stBaseButton-secondary"]:hover {
                background-color: rgba(255, 255, 255, 0.45) !important;
                border-color: transparent !important;
            }
            .st-key-nav_seg_m1 button[kind="secondary"]:hover p,
            .st-key-nav_seg_m2 button[kind="secondary"]:hover p {
                color: #1E293B !important;
            }

            /* Monospace numeric alignment */
            .hmi-mono, [data-testid="stDataFrame"] {
                font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace !important;
                font-variant-numeric: tabular-nums;
            }

            /* Low-profile KPI cards */
            .hmi-kpi {
                position: relative;
                overflow: visible !important;
                background: var(--hmi-card);
                border: 1px solid var(--hmi-border);
                border-radius: 10px;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
                padding: 0.85rem 1rem;
                min-height: 114px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }
            .hmi-kpi-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 0.4rem;
            }
            .hmi-kpi-label {
                font-size: 0.78rem;
                font-weight: 600;
                color: var(--hmi-muted);
                text-transform: uppercase;
                letter-spacing: 0.03em;
            }
            .hmi-kpi-value {
                font-family: 'IBM Plex Mono', monospace;
                font-variant-numeric: tabular-nums;
                font-size: 1.45rem;
                font-weight: 600;
                color: var(--hmi-heading);
                line-height: 1.2;
                margin: 0.3rem 0;
            }
            .hmi-kpi-sub {
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                gap: 0.4rem;
                font-size: 0.78rem;
                color: var(--hmi-muted);
            }

            /* Edge-Safe Instant CSS Hover/Focus Tooltip */
            .hmi-tip {
                position: relative;
                display: inline-flex;
                align-items: center;
                vertical-align: middle;
                flex-shrink: 0;
            }
            .hmi-tip-icon {
                width: 18px;
                height: 18px;
                border-radius: 999px;
                border: 1px solid #CBD5E1;
                background: #F8FAFC;
                color: #475569;
                font-family: 'IBM Plex Mono', monospace;
                font-size: 0.7rem;
                font-weight: 600;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                cursor: help;
                padding: 0;
                line-height: 1;
            }
            .hmi-tip:hover .hmi-tip-icon,
            .hmi-tip:focus-within .hmi-tip-icon {
                border-color: var(--hmi-petrol);
                color: var(--hmi-petrol);
                background: var(--hmi-petrol-soft);
            }
            .hmi-tip-box {
                visibility: hidden;
                opacity: 0;
                pointer-events: none;
                position: absolute;
                top: calc(100% + 7px);
                width: 295px;
                max-width: 80vw;
                background: #0F172A;
                color: #F8FAFC;
                font-family: 'Inter', sans-serif;
                font-size: 0.76rem;
                font-weight: 400;
                line-height: 1.45;
                text-transform: none;
                letter-spacing: normal;
                padding: 0.65rem 0.75rem;
                border-radius: 8px;
                border: 1px solid #334155;
                box-shadow: 0 10px 25px rgba(15, 23, 42, 0.22);
                z-index: 9999;
                transition: opacity 0.12s ease;
            }
            .hmi-tip--center .hmi-tip-box {
                left: 50%;
                transform: translateX(-50%);
            }
            .hmi-tip--left .hmi-tip-box {
                left: 0;
            }
            .hmi-tip--right .hmi-tip-box {
                right: 0;
            }
            .hmi-tip:hover .hmi-tip-box,
            .hmi-tip:focus-within .hmi-tip-box {
                visibility: visible;
                opacity: 1;
            }

            /* Status pills (always paired with symbol/text, never color alone) */
            .hmi-pill {
                display: inline-flex;
                align-items: center;
                gap: 0.28rem;
                padding: 0.14rem 0.5rem;
                border-radius: 999px;
                font-size: 0.75rem;
                font-weight: 600;
                font-family: 'IBM Plex Mono', monospace;
                font-variant-numeric: tabular-nums;
                white-space: nowrap;
            }
            .hmi-pill--ok {
                background: #ECFDF5;
                color: #047857;
                border: 1px solid #A7F3D0;
            }
            .hmi-pill--warn {
                background: #FFFBEB;
                color: #B45309;
                border: 1px solid #FDE68A;
            }
            .hmi-pill--crit {
                background: #FEF2F2;
                color: #B91C1C;
                border: 1px solid #FECACA;
            }
            .hmi-pill--neutral {
                background: #F1F5F9;
                color: #334155;
                border: 1px solid #CBD5E1;
            }
            .hmi-pill--petrol {
                background: #ECFEFF;
                color: #0E7490;
                border: 1px solid #A5F3FC;
            }

            /* Biochemical 3-metric inline grid */
            .hmi-chem-grid {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 0.45rem;
                margin-top: 0.35rem;
            }
            .hmi-chem-cell {
                background: #F8FAFC;
                border: 1px solid var(--hmi-border);
                border-radius: 7px;
                padding: 0.35rem 0.45rem;
                text-align: center;
            }
            .hmi-chem-cell-k {
                font-size: 0.68rem;
                color: var(--hmi-muted);
                font-weight: 600;
            }
            .hmi-chem-cell-v {
                font-family: 'IBM Plex Mono', monospace;
                font-variant-numeric: tabular-nums;
                font-size: 0.88rem;
                font-weight: 600;
                color: var(--hmi-heading);
            }

            /* Constraint progress bars */
            .hmi-constraint {
                padding: 0.55rem 0;
                border-bottom: 1px solid #F1F5F9;
            }
            .hmi-constraint:last-child {
                border-bottom: none;
            }
            .hmi-constraint-head {
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 0.83rem;
                margin-bottom: 0.32rem;
            }
            .hmi-constraint-name {
                font-weight: 600;
                color: var(--hmi-text);
            }
            .hmi-constraint-val {
                font-family: 'IBM Plex Mono', monospace;
                font-variant-numeric: tabular-nums;
                font-size: 0.82rem;
                color: var(--hmi-text);
            }
            .hmi-bar-track {
                position: relative;
                width: 100%;
                height: 10px;
                background: #E2E8F0;
                border-radius: 999px;
                overflow: hidden;
            }
            .hmi-bar-safe {
                position: absolute;
                top: 0;
                bottom: 0;
                background: rgba(5, 150, 105, 0.16);
                border-left: 1px dashed #059669;
                border-right: 1px dashed #059669;
            }
            .hmi-bar-fill {
                position: relative;
                height: 100%;
                border-radius: 999px;
            }

            /* Module 2 Status Banner (4px left indicator) */
            .hmi-banner {
                position: relative;
                overflow: visible !important;
                border-left: 4px solid var(--hmi-ok);
                padding-left: 0.85rem;
            }
            .hmi-banner--warning {
                border-left-color: var(--hmi-warn);
            }
            .hmi-banner--critical {
                border-left-color: var(--hmi-crit);
            }
            .hmi-banner-title {
                font-size: 1.04rem;
                font-weight: 700;
                color: var(--hmi-heading);
                margin: 0.3rem 0 0.2rem 0;
                display: flex;
                align-items: center;
                gap: 0.45rem;
            }
            .hmi-banner-desc {
                font-size: 0.86rem;
                color: var(--hmi-muted);
                margin: 0 0 0.45rem 0;
                line-height: 1.4;
            }

            /* Module 2 Sparkline Sensor Card */
            .hmi-sensor {
                position: relative;
                overflow: visible !important;
                background: var(--hmi-card);
                border: 1px solid var(--hmi-border);
                border-radius: 10px;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
                padding: 0.78rem 0.9rem 0.65rem 0.9rem;
            }
            .hmi-sensor-top {
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 0.35rem;
            }
            .hmi-sensor-name-wrap {
                display: inline-flex;
                align-items: center;
                gap: 0.35rem;
            }
            .hmi-sensor-name {
                font-size: 0.8rem;
                font-weight: 600;
                color: var(--hmi-text);
            }
            .hmi-sensor-range {
                font-family: 'IBM Plex Mono', monospace;
                font-size: 0.72rem;
                color: var(--hmi-muted);
            }
            .hmi-sensor-mid {
                display: flex;
                justify-content: space-between;
                align-items: baseline;
                margin: 0.25rem 0 0.35rem 0;
            }
            .hmi-sensor-val {
                font-family: 'IBM Plex Mono', monospace;
                font-variant-numeric: tabular-nums;
                font-size: 1.32rem;
                font-weight: 600;
                color: var(--hmi-heading);
            }
            .hmi-sensor-delta {
                font-family: 'IBM Plex Mono', monospace;
                font-size: 0.76rem;
                color: var(--hmi-muted);
            }
            .hmi-sensor-foot {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-top: 0.2rem;
            }
            .hmi-card-title-row {
                display: inline-flex;
                align-items: center;
                gap: 0.45rem;
                margin-bottom: 0.15rem;
            }
            .hmi-card-title {
                font-size: 0.96rem;
                font-weight: 700;
                color: var(--hmi-heading);
                margin: 0;
            }
            .hmi-audit-chips {
                display: flex;
                flex-wrap: wrap;
                gap: 0.65rem;
                margin-top: 0.45rem;
                align-items: center;
            }
            .hmi-audit-chip {
                display: inline-flex;
                align-items: center;
                gap: 0.35rem;
                background: #F8FAFC;
                border: 1px solid var(--hmi-border);
                border-radius: 8px;
                padding: 0.28rem 0.55rem;
                font-size: 0.78rem;
                color: var(--hmi-text);
            }
        </style>
        """
    )


def render_tooltip_icon(text: str, align: str = "center") -> str:
    """Return an edge-safe, keyboard-focusable '?' HTML tooltip badge."""
    align_cls = align if align in ("left", "center", "right") else "center"
    safe_text = escape(text)
    return (
        f'<span class="hmi-tip hmi-tip--{align_cls}">'
        f'<button type="button" class="hmi-tip-icon" aria-label="{escape(text, quote=True)}">?</button>'
        f'<span class="hmi-tip-box" role="tooltip">{safe_text}</span>'
        f"</span>"
    )


def apply_isa101_layout(
    fig: go.Figure,
    *,
    height: int = 330,
    show_legend: bool = True,
    margin: dict[str, int] | None = None,
) -> go.Figure:
    """Apply calm ISA-101 HMI styling to any Plotly figure."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color=TEXT_PRIMARY),
        height=height,
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.16,
            xanchor="left",
            x=0.0,
            font=dict(size=11, color=TEXT_MUTED),
        ),
        margin=margin or dict(l=24, r=24, t=24, b=48),
        hoverlabel=dict(
            bgcolor=BG_CARD,
            bordercolor=BORDER_SUBTLE,
            font=dict(family="IBM Plex Mono, monospace", size=11, color=TEXT_PRIMARY),
        ),
    )
    fig.update_xaxes(
        automargin=True,
        title_standoff=10,
        showgrid=False,
        linecolor=BORDER_SUBTLE,
        tickfont=dict(family="IBM Plex Mono, monospace", size=11, color=TEXT_MUTED),
        title_font=dict(family="Inter, sans-serif", size=11, color=TEXT_MUTED),
    )
    fig.update_yaxes(
        automargin=True,
        title_standoff=14,
        showgrid=True,
        gridcolor=GRID_SUBTLE,
        gridwidth=1,
        zeroline=False,
        linecolor=BORDER_SUBTLE,
        tickfont=dict(family="IBM Plex Mono, monospace", size=11, color=TEXT_MUTED),
        title_font=dict(family="Inter, sans-serif", size=11, color=TEXT_MUTED),
    )
    return fig


def build_inline_sparkline_svg(
    values: Sequence[float],
    color: str,
    safe_low: float | None = None,
    safe_high: float | None = None,
    width: int = 220,
    height: int = 40,
) -> str:
    """Build a lightweight inline SVG sparkline with an optional safe-zone band."""
    pts = [float(v) for v in values]
    if len(pts) < 2:
        return ""

    min_v = min(pts)
    max_v = max(pts)
    if safe_low is not None:
        min_v = min(min_v, safe_low)
    if safe_high is not None:
        max_v = max(max_v, safe_high)

    span = max(max_v - min_v, 1e-6)
    pad_y = 4.0
    usable_h = height - 2.0 * pad_y

    def _to_y(val: float) -> float:
        norm = (val - min_v) / span
        return height - pad_y - norm * usable_h

    coords: list[str] = []
    n_pts = len(pts)
    for idx, val in enumerate(pts):
        x = (idx / max(n_pts - 1, 1)) * (width - 6) + 3
        y = _to_y(val)
        coords.append(f"{x:.1f},{y:.1f}")

    safe_rect = ""
    if safe_low is not None and safe_high is not None:
        y_top = _to_y(safe_high)
        y_bot = _to_y(safe_low)
        rect_h = max(y_bot - y_top, 1.0)
        safe_rect = (
            f'<rect x="0" y="{y_top:.1f}" width="{width}" height="{rect_h:.1f}" '
            f'fill="rgba(5, 150, 105, 0.09)" />'
        )

    last_x, last_y = coords[-1].split(",")
    safe_color = escape(color, quote=True)
    points_str = " ".join(coords)
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" '
        f'preserveAspectRatio="none" aria-hidden="true">'
        f"{safe_rect}"
        f'<polyline fill="none" stroke="{safe_color}" stroke-width="1.9" '
        f'stroke-linecap="round" stroke-linejoin="round" points="{points_str}" />'
        f'<circle cx="{last_x}" cy="{last_y}" r="2.8" fill="{safe_color}" />'
        f"</svg>"
    )
