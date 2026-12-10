"""Presentation-layer TL / EUR currency conversion and formatting helpers.

All mathematical optimization and ML calculations run strictly in Turkish Lira
(TL). This module converts and formats display outputs into TL or EUR using
the active reference exchange rate without mutating business logic.
"""

from __future__ import annotations

from src.data.constants import REFERENCE_EUR_TO_TL

DEFAULT_CURRENCY: str = "TL"
SUPPORTED_CURRENCIES: tuple[str, ...] = ("TL", "EUR")
DEFAULT_FX_RATE: float = REFERENCE_EUR_TO_TL
MIN_FX_RATE: float = 20.0
MAX_FX_RATE: float = 150.0
FX_RATE_STEP: float = 0.50


def normalize_currency(currency: str) -> str:
    """Return canonical display currency code ('TL' or 'EUR')."""
    return "EUR" if str(currency).upper() == "EUR" else "TL"


def secondary_currency(currency: str) -> str:
    """Return the reciprocal reference currency code for secondary pills."""
    return "TL" if normalize_currency(currency) == "EUR" else "EUR"


def currency_symbol(currency: str) -> str:
    """Return the compact currency symbol ('₺' or '€')."""
    return "€" if normalize_currency(currency) == "EUR" else "₺"


def currency_label(currency: str, lang: str = "en") -> str:
    """Return localized compact currency label for card titles and headers."""
    norm = normalize_currency(currency)
    if norm == "EUR":
        return "€" if lang == "tr" else "EUR"
    return "₺" if lang == "tr" else "TL"


def convert_from_tl(
    amount_tl: float,
    currency: str,
    fx_rate: float = DEFAULT_FX_RATE,
) -> float:
    """Convert a TL amount to the requested display currency."""
    rate = float(fx_rate)
    if rate <= 0.0:
        raise ValueError("fx_rate must be positive.")
    norm = normalize_currency(currency)
    if norm == "EUR":
        return float(amount_tl) / rate
    return float(amount_tl)


def format_money(
    amount_tl: float,
    currency: str,
    fx_rate: float = DEFAULT_FX_RATE,
    *,
    decimals: int = 0,
    signed: bool = False,
) -> str:
    """Convert a TL figure and format it with currency symbol and clean sign."""
    val = convert_from_tl(amount_tl, currency, fx_rate=fx_rate)
    threshold = 10.0 ** (-(decimals + 2))
    if abs(val) < threshold:
        val = 0.0

    if val < 0.0:
        sign = "-"
    elif signed and val > 0.0:
        sign = "+"
    else:
        sign = ""

    norm = normalize_currency(currency)
    if norm == "EUR":
        return f"{sign}€{abs(val):,.{decimals}f}"
    return f"{sign}{abs(val):,.{decimals}f} ₺"


def format_secondary_pill(
    amount_tl: float,
    display_currency: str,
    fx_rate: float = DEFAULT_FX_RATE,
    *,
    suffix: str = "",
    decimals: int = 0,
) -> str:
    """Format the reciprocal currency reference badge (e.g. '≈ €981/day')."""
    target = secondary_currency(display_currency)
    formatted = format_money(
        amount_tl,
        target,
        fx_rate=fx_rate,
        decimals=decimals,
        signed=False,
    )
    return f"≈ {formatted}{suffix}"
