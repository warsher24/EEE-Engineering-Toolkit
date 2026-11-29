"""AC reactance, series RLC, and resonance calculations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .calculations import CalculationResult, format_number


REACTANCE_TOLERANCE_OHMS = 1e-4


def format_net_reactance(value: float) -> str:
    if abs(value) <= REACTANCE_TOLERANCE_OHMS:
        return "≈ 0.0000 Ω"
    return f"{format_number(value)} Ω"


def format_phase_angle(value: float) -> str:
    displayed_value = 0.0 if abs(value) < 0.0001 else value
    return f"{displayed_value:.4f}°"


def format_power_factor(value: float) -> str:
    return f"{value:.4f}"


@dataclass(frozen=True)
class SeriesRLCResult:
    inductive_reactance: float
    capacitive_reactance: float
    net_reactance: float
    impedance: float
    phase_angle_degrees: float
    power_factor: float
    circuit_type: str
    formula: str
    steps: tuple[str, ...]


def _positive_number(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a positive number.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{name} must be a valid number.") from error
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return number


def _scaled_value(value: object, name: str, unit: str, supported: dict[str, float]) -> float:
    if unit not in supported:
        raise ValueError(f"{name} unit must be one of: {', '.join(supported)}.")
    return _positive_number(value, name) * supported[unit]


def _validate_result(value: float, name: str) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} is outside the supported numeric range.")
    return value


def calculate_inductive_reactance(
    frequency_hz: object, inductance: object, inductance_unit: str = "H"
) -> CalculationResult:
    """Calculate XL = 2πfL, accepting inductance in H or mH."""
    frequency = _positive_number(frequency_hz, "Frequency")
    inductance_h = _scaled_value(
        inductance, "Inductance", inductance_unit, {"H": 1.0, "mH": 1e-3}
    )
    reactance = _validate_result(2 * math.pi * frequency * inductance_h, "Reactance")
    formula = "XL = 2 x π x f x L"
    steps = (
        f"XL = 2 x π x {frequency:.6g} Hz x {inductance_h:.6g} H",
        f"XL = {reactance:.6g} Ω",
    )
    return CalculationResult(reactance, "Ω", formula, steps)


def calculate_capacitive_reactance(
    frequency_hz: object, capacitance: object, capacitance_unit: str = "F"
) -> CalculationResult:
    """Calculate XC = 1/(2πfC), accepting capacitance in F or µF."""
    frequency = _positive_number(frequency_hz, "Frequency")
    capacitance_f = _scaled_value(
        capacitance, "Capacitance", capacitance_unit, {"F": 1.0, "µF": 1e-6}
    )
    denominator = 2 * math.pi * frequency * capacitance_f
    if not math.isfinite(denominator) or denominator <= 0:
        raise ValueError(
            "Frequency and capacitance produce a denominator outside the supported range."
        )
    reactance = _validate_result(1 / denominator, "Reactance")
    formula = "XC = 1 / (2 x π x f x C)"
    steps = (
        f"XC = 1 / (2 x π x {frequency:.6g} Hz x {capacitance_f:.6g} F)",
        f"XC = {reactance:.6g} Ω",
    )
    return CalculationResult(reactance, "Ω", formula, steps)


def calculate_series_rlc(
    resistance: object,
    inductance: object,
    capacitance: object,
    frequency_hz: object,
) -> SeriesRLCResult:
    """Calculate reactances, impedance, phase, and power factor for series RLC."""
    r = _positive_number(resistance, "Resistance")
    l = _positive_number(inductance, "Inductance")
    c = _positive_number(capacitance, "Capacitance")
    frequency = _positive_number(frequency_hz, "Frequency")

    xl = _validate_result(2 * math.pi * frequency * l, "Inductive reactance")
    capacitive_denominator = 2 * math.pi * frequency * c
    if not math.isfinite(capacitive_denominator) or capacitive_denominator <= 0:
        raise ValueError(
            "Frequency and capacitance produce a denominator outside the supported range."
        )
    xc = _validate_result(1 / capacitive_denominator, "Capacitive reactance")

    net_reactance = xl - xc
    if not math.isfinite(net_reactance):
        raise ValueError("Net reactance is outside the supported numeric range.")
    if abs(net_reactance) <= REACTANCE_TOLERANCE_OHMS:
        circuit_type = "At resonance"
    elif net_reactance > REACTANCE_TOLERANCE_OHMS:
        circuit_type = "Inductive"
    else:
        circuit_type = "Capacitive"

    impedance = _validate_result(math.hypot(r, net_reactance), "Impedance")
    phase_angle = math.degrees(math.atan(net_reactance / r))
    power_factor = r / impedance
    formula = (
        "XL = 2πfL; XC = 1/(2πfC); X = XL - XC; "
        "Z = √(R² + X²); φ = tan⁻¹(X/R); PF = R/Z"
    )
    steps = (
        f"XL = 2 x π x {frequency:.6g} Hz x {l:.6g} H = {xl:.6g} Ω",
        f"XC = 1 / (2 x π x {frequency:.6g} Hz x {c:.6g} F) = {xc:.6g} Ω",
        f"X = XL - XC = {net_reactance:.6g} Ω",
        f"Z = √({r:.6g}² + {net_reactance:.6g}²) = {impedance:.6g} Ω",
        f"φ = tan⁻¹(X/R) = {phase_angle:.6g}°",
        f"PF = R/Z = {power_factor:.6g}",
    )
    return SeriesRLCResult(
        xl,
        xc,
        net_reactance,
        impedance,
        phase_angle,
        power_factor,
        circuit_type,
        formula,
        steps,
    )


def calculate_resonant_frequency(
    inductance: object,
    capacitance: object,
    inductance_unit: str = "H",
    capacitance_unit: str = "F",
) -> CalculationResult:
    """Calculate series resonance frequency in Hz."""
    inductance_h = _scaled_value(
        inductance, "Inductance", inductance_unit, {"H": 1.0, "mH": 1e-3}
    )
    capacitance_f = _scaled_value(
        capacitance, "Capacitance", capacitance_unit, {"F": 1.0, "µF": 1e-6}
    )
    lc_product = inductance_h * capacitance_f
    if not math.isfinite(lc_product) or lc_product <= 0:
        raise ValueError(
            "Inductance and capacitance produce a value outside the supported range."
        )
    denominator = 2 * math.pi * math.sqrt(lc_product)
    if not math.isfinite(denominator) or denominator <= 0:
        raise ValueError(
            "Inductance and capacitance produce a denominator outside the supported range."
        )
    frequency = _validate_result(1 / denominator, "Resonant frequency")
    formula = "fr = 1 / (2 x π x √(L x C))"
    steps = (
        f"fr = 1 / (2 x π x √({inductance_h:.6g} H x {capacitance_f:.6g} F))",
        f"fr = {frequency:.6g} Hz",
    )
    return CalculationResult(frequency, "Hz", formula, steps)
