"""Voltage and current phasor calculations using RMS magnitudes."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class PhasorResult:
    voltage_rms: float
    current_rms: float
    voltage_phasor: complex
    current_phasor: complex
    phase_angle_degrees: float
    current_angle_degrees: float
    relationship: str
    formula: str
    steps: tuple[str, ...]


@dataclass(frozen=True)
class VisualPhasorGeometry:
    origin: tuple[float, float]
    voltage_end: tuple[float, float]
    current_end: tuple[float, float]
    voltage_length: float
    current_length: float
    legend_position: tuple[float, float]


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


def calculate_voltage_current_phasors(
    voltage_rms: object,
    current_rms: object,
    voltage_current_phase_degrees: object,
) -> PhasorResult:
    """Use voltage as the 0° reference; positive phase means current lags."""
    voltage = _positive_number(voltage_rms, "Voltage")
    current = _positive_number(current_rms, "Current")
    if isinstance(voltage_current_phase_degrees, bool):
        raise ValueError("Phase angle must be a valid number.")
    try:
        phase = float(voltage_current_phase_degrees)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("Phase angle must be a valid number.") from error
    if not math.isfinite(phase) or not -180 <= phase <= 180:
        raise ValueError("Phase angle must be between -180° and 180°.")

    current_angle = -phase
    current_radians = math.radians(current_angle)
    voltage_phasor = complex(voltage, 0)
    current_phasor = complex(
        current * math.cos(current_radians),
        current * math.sin(current_radians),
    )
    if abs(phase) < 1e-9:
        relationship = "In phase (unity power factor)"
    elif phase > 0:
        relationship = "Lagging current (inductive)"
    else:
        relationship = "Leading current (capacitive)"
    formula = "V = V∠0°; I = I∠(-φ)"
    steps = (
        f"V = {voltage:.6g} ∠ 0° V RMS",
        f"I = {current:.6g} ∠ {current_angle:.6g}° A RMS",
        f"Current is {relationship.lower()} relative to voltage.",
    )
    return PhasorResult(
        voltage,
        current,
        voltage_phasor,
        current_phasor,
        phase,
        current_angle,
        relationship,
        formula,
        steps,
    )


def calculate_visual_phasor_geometry(
    width: float,
    height: float,
    current_angle_degrees: float,
) -> VisualPhasorGeometry:
    """Calculate responsive, independently normalized arrow geometry."""
    width = max(float(width), 340.0)
    height = max(float(height), 230.0)
    origin = (width / 2.0, height / 2.0)
    margin = 24.0
    available_radius = max(
        32.0,
        0.38 * min(width - 2 * margin, height - 2 * margin),
    )
    voltage_length = available_radius
    current_length = available_radius

    voltage_end = (
        origin[0] + voltage_length,
        origin[1],
    )
    current_radians = math.radians(current_angle_degrees)
    current_end = (
        origin[0] + current_length * math.cos(current_radians),
        origin[1] - current_length * math.sin(current_radians),
    )
    legend_position = (width / 2.0, height - 12.0)
    return VisualPhasorGeometry(
        origin,
        voltage_end,
        current_end,
        voltage_length,
        current_length,
        legend_position,
    )
