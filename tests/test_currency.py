"""Unit tests for presentation-layer TL / EUR currency conversion helpers."""

from __future__ import annotations

import pytest

from src.ui.currency import (
    DEFAULT_CURRENCY,
    DEFAULT_FX_RATE,
    SUPPORTED_CURRENCIES,
    convert_from_tl,
    currency_label,
    currency_symbol,
    format_money,
    format_secondary_pill,
    normalize_currency,
    secondary_currency,
)


def test_currency_metadata_and_round_trip_conversion() -> None:
    """Verify TL -> EUR and reciprocal EUR -> TL conversion accuracy."""
    assert DEFAULT_CURRENCY == "TL"
    assert SUPPORTED_CURRENCIES == ("TL", "EUR")
    assert normalize_currency("eur") == "EUR"
    assert normalize_currency("invalid") == "TL"
    assert secondary_currency("TL") == "EUR"
    assert secondary_currency("EUR") == "TL"
    assert currency_symbol("TL") == "₺"
    assert currency_symbol("EUR") == "€"
    assert currency_label("EUR", "en") == "EUR"
    assert currency_label("EUR", "tr") == "€"

    amount_tl = 55500.0
    amount_eur = convert_from_tl(amount_tl, "EUR", fx_rate=DEFAULT_FX_RATE)
    assert amount_eur == pytest.approx(1000.0, rel=1e-9)
    assert convert_from_tl(amount_tl, "TL", fx_rate=DEFAULT_FX_RATE) == pytest.approx(55500.0)
    assert amount_eur * DEFAULT_FX_RATE == pytest.approx(amount_tl, rel=1e-9)

    custom_eur = convert_from_tl(60000.0, "EUR", fx_rate=60.0)
    assert custom_eur == pytest.approx(1000.0, rel=1e-9)

    with pytest.raises(ValueError):
        convert_from_tl(1000.0, "EUR", fx_rate=0.0)


def test_format_money_zero_signed_and_negative_gate_fee() -> None:
    """Verify clean formatting for zero, negative gate fees, and signed uplifts."""
    assert format_money(-75.0, "TL", 55.50, decimals=0) == "-75 ₺"
    assert format_money(-75.0, "EUR", 55.50, decimals=2) == "-€1.35"
    assert format_money(-1e-9, "EUR", 55.50, decimals=2) == "€0.00"
    assert format_money(0.0, "TL", 55.50, decimals=0, signed=True) == "0 ₺"
    assert format_money(55500.0, "EUR", 55.50, decimals=0, signed=True) == "+€1,000"
    assert format_money(55500.0, "TL", 55.50, decimals=0, signed=True) == "+55,500 ₺"


def test_format_secondary_pill_reciprocal_display() -> None:
    """Secondary reference badge must invert between EUR and TL cleanly."""
    assert format_secondary_pill(55500.0, "TL", 55.50, suffix="/day") == "≈ €1,000/day"
    assert format_secondary_pill(55500.0, "EUR", 55.50, suffix="/day") == "≈ 55,500 ₺/day"
