"""Conversions between common SI multiples of electrical units."""

from __future__ import annotations

import math


UNIT_FACTORS: dict[str, tuple[str, float]] = {
    "V": ("Voltage", 1.0),
    "mV": ("Voltage", 1e-3),
    "kV": ("Voltage", 1e3),
    "A": ("Current", 1.0),
    "mA": ("Current", 1e-3),
    "µA": ("Current", 1e-6),
    "Ω": ("Resistance", 1.0),
    "kΩ": ("Resistance", 1e3),
    "MΩ": ("Resistance", 1e6),
    "W": ("Power", 1.0),
    "mW": ("Power", 1e-3),
    "kW": ("Power", 1e3),
}


def convert_units(value: object, from_unit: str, to_unit: str) -> float:
    """Convert a numeric value between compatible units."""
    if from_unit not in UNIT_FACTORS or to_unit not in UNIT_FACTORS:
        raise ValueError("Choose supported units for both fields.")
    if UNIT_FACTORS[from_unit][0] != UNIT_FACTORS[to_unit][0]:
        raise ValueError("Units must belong to the same measurement type.")
    if isinstance(value, bool):
        raise ValueError("Enter a valid number.")
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError("Enter a valid number.") from error
    if not math.isfinite(number):
        raise ValueError("Enter a finite number.")
    converted = number * UNIT_FACTORS[from_unit][1] / UNIT_FACTORS[to_unit][1]
    if not math.isfinite(converted):
        raise ValueError("The converted value is outside the supported numeric range.")
    return converted
