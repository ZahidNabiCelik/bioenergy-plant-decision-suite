"""Unit tests for Phase 4.6 EN/TR i18n dictionary completeness and consistency."""

from __future__ import annotations

import re
import string

from src.data.constants import FEEDSTOCK_ORDER, TELEMETRY_SCENARIOS
from src.models.anomaly_detector import (
    ACTION_CODES_BY_DIAGNOSIS,
    DIAGNOSIS_CODES,
    RISK_LEVELS,
)
from src.ui.i18n import (
    DEFAULT_LANGUAGE,
    INFEASIBILITY_REASON_CODES,
    MODULE1_PRESET_CODES,
    SUPPORTED_LANGUAGES,
    TRANSLATIONS,
    t,
)

FORMATTER = string.Formatter()
LATEX_MATH_PATTERN = re.compile(r"\$[^$]+\$")

REQUIRED_TOOLTIP_KEYS: tuple[str, ...] = (
    "tooltip.nav_methodology",
    "tooltip.nav_currency",
    "tooltip.nav_language",
    "tooltip.m1_preset",
    "tooltip.m1_pop_prices",
    "tooltip.m1_fx_rate",
    "tooltip.m1_pop_bounds",
    "tooltip.m1_pop_reactor",
    "tooltip.m1_reset",
    "tooltip.m1_btn_apply",
    "tooltip.m1_slider_elec",
    "tooltip.m1_slider_cost",
    "tooltip.m1_slider_bounds",
    "tooltip.m1_slider_temp",
    "tooltip.m1_slider_dm",
    "tooltip.m1_slider_olr",
    "tooltip.m1_view_toggle",
    "tooltip.m1_kpi_daily_profit",
    "tooltip.m1_kpi_methane",
    "tooltip.m1_kpi_annual_profit",
    "tooltip.m1_kpi_biochem",
    "tooltip.m1_card_recipe",
    "tooltip.m1_card_profit_constraints",
    "tooltip.m1_lp_ml_gap",
    "tooltip.m1_temp_alpha",
    "tooltip.m2_scenario",
    "tooltip.m2_window",
    "tooltip.m2_rules_pop",
    "tooltip.m2_status_banner",
    "tooltip.m2_actions_pop",
    "tooltip.m2_sensor_temp",
    "tooltip.m2_sensor_ph",
    "tooltip.m2_sensor_ch4",
    "tooltip.m2_sensor_fostac",
    "tooltip.m2_chart_card",
)


def _extract_placeholders(text: str) -> set[str]:
    stripped = LATEX_MATH_PATTERN.sub("", text)
    return {
        field_name
        for _, field_name, _, _ in FORMATTER.parse(stripped)
        if field_name is not None
    }


def test_en_and_tr_keys_match_exactly() -> None:
    """EN and TR translation dictionaries must have identical keys and non-empty values."""
    assert DEFAULT_LANGUAGE == "en"
    assert SUPPORTED_LANGUAGES == ("en", "tr")

    en_keys = set(TRANSLATIONS["en"].keys())
    tr_keys = set(TRANSLATIONS["tr"].keys())
    assert en_keys == tr_keys

    for key in en_keys:
        en_val = TRANSLATIONS["en"][key]
        tr_val = TRANSLATIONS["tr"][key]
        assert isinstance(en_val, str) and en_val.strip() != ""
        assert isinstance(tr_val, str) and tr_val.strip() != ""
        assert _extract_placeholders(en_val) == _extract_placeholders(tr_val)


def test_all_domain_raw_codes_and_tooltips_have_translations() -> None:
    """Every raw code, module card key, and 3-part tooltip must have EN & TR entries."""
    for lang in SUPPORTED_LANGUAGES:
        for code in FEEDSTOCK_ORDER:
            assert f"feedstock.{code}" in TRANSLATIONS[lang]

        for preset in MODULE1_PRESET_CODES:
            assert f"module1.preset.{preset}" in TRANSLATIONS[lang]

        for scenario in TELEMETRY_SCENARIOS:
            assert f"scenario.{scenario}" in TRANSLATIONS[lang]

        for risk in RISK_LEVELS:
            assert f"risk.{risk}" in TRANSLATIONS[lang]

        for diag in DIAGNOSIS_CODES:
            assert f"diagnosis.{diag}.title" in TRANSLATIONS[lang]
            assert f"diagnosis.{diag}.desc" in TRANSLATIONS[lang]

        for action_list in ACTION_CODES_BY_DIAGNOSIS.values():
            for action_code in action_list:
                assert f"action.{action_code}" in TRANSLATIONS[lang]

        for reason in INFEASIBILITY_REASON_CODES:
            assert f"infeasible.{reason}" in TRANSLATIONS[lang]

        for nav_key in (
            "nav.mod1_title",
            "nav.mod2_title",
        ):
            assert nav_key in TRANSLATIONS[lang]

        for tip_key in REQUIRED_TOOLTIP_KEYS:
            assert tip_key in TRANSLATIONS[lang]
            assert len(TRANSLATIONS[lang][tip_key].split(".")) >= 3


def test_no_em_dash_in_translations() -> None:
    """EN and TR translation dictionaries must never contain em-dash (U+2014)."""
    for lang in SUPPORTED_LANGUAGES:
        for key, value in TRANSLATIONS[lang].items():
            assert "\u2014" not in value, f"Em-dash found in {lang}.{key}: {value}"


def test_translation_helper_behavior() -> None:
    """Verify default English, Turkish switching, formatting, and safe fallbacks."""
    assert t("feedstock.cow_manure") == "Cattle Manure"
    assert t("feedstock.cow_manure", "tr") == "İnek Gübresi"
    assert t("feedstock.cow_manure", "fr") == "Cattle Manure"
    assert t("missing.sample.key", "en") == "missing.sample.key"
    assert "32" in t("module2.lead_time_chip", "en", warn=76, lead=32)
