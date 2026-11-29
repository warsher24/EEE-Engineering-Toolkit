"""Series and parallel combinations of ideal R, L, and C impedances."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ImpedanceResult:
    connection: str
    impedance: complex
    magnitude: float
    phase_angle_degrees: float | None
    rectangular_form: str
    polar_form: str
    formula: str
    steps: tuple[str, ...]


def _positive_number(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a valid positive number.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{name} must be a valid positive number.") from error
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return number


def _rectangular(value: complex) -> str:
    if value.imag < 0:
        return f"{value.real:.6g} - j{abs(value.imag):.6g} Ω"
    return f"{value.real:.6g} + j{value.imag:.6g} Ω"


def calculate_total_impedance(
    elements: Iterable[tuple[str, object]],
    frequency_hz: object,
    connection: str,
) -> ImpedanceResult:
    """Calculate total complex impedance for multiple R, L, and C elements."""
    frequency = _positive_number(frequency_hz, "Frequency")
    normalized_connection = connection.strip().lower()
    if normalized_connection not in ("series", "parallel"):
        raise ValueError("Choose Series or Parallel.")

    raw_elements = list(elements)
    if not raw_elements:
        raise ValueError("Add at least one resistor, inductor, or capacitor.")

    omega = 2 * math.pi * frequency
    impedances: list[complex] = []
    descriptions: list[str] = []
    for index, (raw_kind, raw_value) in enumerate(raw_elements, start=1):
        kind = raw_kind.strip().lower()
        value = _positive_number(raw_value, f"Element {index}")
        if kind in ("r", "resistor"):
            impedance = complex(value, 0)
            label = "R"
        elif kind in ("l", "inductor"):
            impedance = complex(0, omega * value)
            label = "L"
            if not math.isfinite(impedance.imag) or impedance.imag <= 0:
                raise ValueError(
                    f"Inductance for element {index} is outside the supported range."
                )
        elif kind in ("c", "capacitor"):
            denominator = omega * value
            if not math.isfinite(denominator) or denominator <= 0:
                raise ValueError(
                    f"Capacitance for element {index} is outside the supported range."
                )
            capacitive_reactance = 1 / denominator
            if not math.isfinite(capacitive_reactance) or capacitive_reactance <= 0:
                raise ValueError(
                    f"Capacitance for element {index} is outside the supported range."
                )
            impedance = complex(0, -capacitive_reactance)
            label = "C"
        else:
            raise ValueError(f"Element {index} type must be R, L, or C.")

        if not math.isfinite(impedance.real) or not math.isfinite(impedance.imag):
            raise ValueError(f"Element {index} impedance is outside the supported range.")
        impedances.append(impedance)
        descriptions.append(f"{label}{index} = {_rectangular(impedance)}")

    if normalized_connection == "series":
        total = sum(impedances, start=complex(0, 0))
        formula = "Z_total = Z1 + Z2 + ... + Zn"
        steps = tuple(descriptions) + (f"Z_total = {_rectangular(total)}",)
    else:
        total_admittance = sum(
            (1 / impedance for impedance in impedances), start=complex(0, 0)
        )
        if not math.isfinite(total_admittance.real) or not math.isfinite(
            total_admittance.imag
        ):
            raise ValueError(
                "Parallel network admittance is outside the supported numeric range."
            )
        if total_admittance == 0:
            raise ValueError(
                "Parallel resonance produces unbounded impedance for ideal components."
            )
        total = 1 / total_admittance
        formula = "1/Z_total = 1/Z1 + 1/Z2 + ... + 1/Zn"
        steps = tuple(descriptions) + (
            f"Z_total = 1 / Σ(1/Zn) = {_rectangular(total)}",
        )

    if not math.isfinite(total.real) or not math.isfinite(total.imag):
        raise ValueError("Total impedance is outside the supported numeric range.")
    magnitude = abs(total)
    if not math.isfinite(magnitude):
        raise ValueError("Impedance magnitude is outside the supported numeric range.")
    if magnitude == 0:
        phase = None
        polar = "0 Ω (phase undefined)"
    else:
        phase = math.degrees(math.atan2(total.imag, total.real))
        polar = f"{magnitude:.6g} Ω ∠ {phase:.6g}°"

    return ImpedanceResult(
        normalized_connection.title(),
        total,
        magnitude,
        phase,
        _rectangular(total),
        polar,
        formula,
        steps,
    )
