"""Core electrical calculation functions, independent of the user interface."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class CalculationResult:
    value: float
    unit: str
    formula: str
    steps: tuple[str, ...]


def _positive_number(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a positive number.")
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be a valid number.") from error
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return number


def _known_values(
    unknown: str,
    required: tuple[str, ...],
    values: Mapping[str, object],
) -> dict[str, float]:
    if unknown not in required:
        raise ValueError(f"Choose a value to calculate: {', '.join(required)}.")

    for name, value in values.items():
        if name not in required and value is not None and str(value).strip():
            raise ValueError("Enter exactly two known values.")

    known: dict[str, float] = {}
    for name in required:
        if name == unknown:
            continue
        value = values.get(name)
        if value is not None and str(value).strip():
            known[name] = _positive_number(value, name)
    if len(known) != 2:
        raise ValueError("Enter exactly two known values.")
    return known


def _validate_result(value: float) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError("The calculated result is outside the supported numeric range.")
    return value


def calculate_ohms_law(
    unknown: str, values: Mapping[str, object]
) -> CalculationResult:
    """Calculate voltage, current, or resistance from the other two values."""
    known = _known_values(
        unknown, ("Voltage", "Current", "Resistance"), values
    )
    if unknown == "Voltage":
        value = known["Current"] * known["Resistance"]
        formula = "V = I x R"
        steps = (
            f"V = {known['Current']:.6g} A x {known['Resistance']:.6g} Ω",
            f"V = {value:.6g} V",
        )
        unit = "V"
    elif unknown == "Current":
        value = known["Voltage"] / known["Resistance"]
        formula = "I = V / R"
        steps = (
            f"I = {known['Voltage']:.6g} V / {known['Resistance']:.6g} Ω",
            f"I = {value:.6g} A",
        )
        unit = "A"
    else:
        value = known["Voltage"] / known["Current"]
        formula = "R = V / I"
        steps = (
            f"R = {known['Voltage']:.6g} V / {known['Current']:.6g} A",
            f"R = {value:.6g} Ω",
        )
        unit = "Ω"
    _validate_result(value)
    return CalculationResult(value, unit, formula, steps)


def calculate_electrical_power(
    unknown: str, values: Mapping[str, object]
) -> CalculationResult:
    """Calculate power, voltage, or current using P = V x I."""
    known = _known_values(unknown, ("Power", "Voltage", "Current"), values)
    if unknown == "Power":
        value = known["Voltage"] * known["Current"]
        formula = "P = V x I"
        steps = (
            f"P = {known['Voltage']:.6g} V x {known['Current']:.6g} A",
            f"P = {value:.6g} W",
        )
        unit = "W"
    elif unknown == "Voltage":
        value = known["Power"] / known["Current"]
        formula = "V = P / I"
        steps = (
            f"V = {known['Power']:.6g} W / {known['Current']:.6g} A",
            f"V = {value:.6g} V",
        )
        unit = "V"
    else:
        value = known["Power"] / known["Voltage"]
        formula = "I = P / V"
        steps = (
            f"I = {known['Power']:.6g} W / {known['Voltage']:.6g} V",
            f"I = {value:.6g} A",
        )
        unit = "A"
    _validate_result(value)
    return CalculationResult(value, unit, formula, steps)


def calculate_resistance_network(
    values: Iterable[object], mode: str
) -> CalculationResult:
    """Calculate equivalent resistance for a series or parallel network."""
    normalized_mode = mode.strip().lower()
    if normalized_mode not in ("series", "parallel"):
        raise ValueError("Choose Series or Parallel.")

    raw_values = list(values)
    if not raw_values or all(
        value is None or not str(value).strip() for value in raw_values
    ):
        raise ValueError("Enter at least one resistor value.")
    if any(value is None or not str(value).strip() for value in raw_values):
        raise ValueError("Provide a value for each resistor.")
    resistors = [
        _positive_number(value, f"Resistor {index}")
        for index, value in enumerate(raw_values, start=1)
    ]

    if normalized_mode == "series":
        result = sum(resistors)
        formula = "R_total = R1 + R2 + ... + Rn"
        steps = (
            "R_total = " + " + ".join(f"{value:.6g} Ω" for value in resistors),
            f"R_total = {result:.6g} Ω",
        )
    else:
        reciprocal_sum = sum(1 / value for value in resistors)
        result = 1 / reciprocal_sum
        formula = "1 / R_total = 1/R1 + 1/R2 + ... + 1/Rn"
        steps = (
            "1 / R_total = "
            + " + ".join(f"1 / {value:.6g} Ω" for value in resistors),
            f"R_total = 1 / {reciprocal_sum:.6g} = {result:.6g} Ω",
        )
    _validate_result(result)
    return CalculationResult(result, "Ω", formula, steps)


def format_number(value: float) -> str:
    """Format a result compactly without hiding small or large magnitudes."""
    return f"{value:.6g}"
