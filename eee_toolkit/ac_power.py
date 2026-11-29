"""Single-phase sinusoidal AC power calculations using RMS quantities."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ACPowerResult:
    active_power: float
    reactive_power: float
    apparent_power: float
    power_factor: float
    phase_angle_degrees: float
    power_factor_type: str
    formula: str
    steps: tuple[str, ...]


def _finite_number(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a valid number.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{name} must be a valid number.") from error
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite.")
    return number


def _positive_number(value: object, name: str) -> float:
    number = _finite_number(value, name)
    if number <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return number


def _power_factor_type(reactive_power: float, apparent_power: float) -> str:
    if abs(reactive_power) <= apparent_power * 1e-12:
        return "Unity power factor"
    if reactive_power > 0:
        return "Lagging power factor (inductive)"
    return "Leading power factor (capacitive)"


def _make_result(
    active: float,
    reactive: float,
    apparent: float,
    formula: str,
    steps: tuple[str, ...],
) -> ACPowerResult:
    if not math.isfinite(apparent) or apparent <= 0:
        raise ValueError("Apparent power must be greater than zero and finite.")
    if not math.isfinite(active) or not math.isfinite(reactive):
        raise ValueError("Calculated power is outside the supported numeric range.")
    power_factor = active / apparent
    phase_angle = math.degrees(math.atan2(reactive, active))
    return ACPowerResult(
        active,
        reactive,
        apparent,
        power_factor,
        phase_angle,
        _power_factor_type(reactive, apparent),
        formula,
        steps,
    )


def calculate_ac_power_from_vi_phase(
    voltage_rms: object, current_rms: object, phase_angle_degrees: object
) -> ACPowerResult:
    """Calculate P, Q, S, and PF from RMS voltage/current and phase angle."""
    voltage = _positive_number(voltage_rms, "Voltage")
    current = _positive_number(current_rms, "Current")
    phase = _finite_number(phase_angle_degrees, "Phase angle")
    if not -90 <= phase <= 90:
        raise ValueError("Phase angle must be between -90° and 90° for a load.")

    apparent = voltage * current
    radians = math.radians(phase)
    active = apparent * math.cos(radians)
    reactive = apparent * math.sin(radians)
    if not math.isfinite(apparent) or apparent <= 0:
        raise ValueError("Apparent power is outside the supported numeric range.")
    formula = "P = V x I x cos(φ); Q = V x I x sin(φ); S = V x I; PF = P/S"
    steps = (
        f"P = {voltage:.6g} V x {current:.6g} A x cos({phase:.6g}°) = {active:.6g} W",
        f"Q = {voltage:.6g} V x {current:.6g} A x sin({phase:.6g}°) = {reactive:.6g} VAR",
        f"S = {voltage:.6g} V x {current:.6g} A = {apparent:.6g} VA",
        f"PF = P/S = {active:.6g}/{apparent:.6g} = {active / apparent:.6g}",
    )
    return _make_result(active, reactive, apparent, formula, steps)


def calculate_ac_power_from_vi_power_factor(
    voltage_rms: object,
    current_rms: object,
    power_factor: object,
    reactive_direction: str,
) -> ACPowerResult:
    """Calculate AC powers from RMS voltage/current and power factor."""
    factor = _finite_number(power_factor, "Power factor")
    if not 0 <= factor <= 1:
        raise ValueError("Power factor must be between 0 and 1.")

    if not isinstance(reactive_direction, str):
        raise ValueError("Choose Leading or Lagging for power-factor direction.")
    direction = reactive_direction.strip().lower()
    if direction not in ("leading", "lagging"):
        raise ValueError("Choose Leading or Lagging for power-factor direction.")

    phase_magnitude = math.degrees(math.acos(factor))
    phase = phase_magnitude if direction == "lagging" else -phase_magnitude
    voltage = _positive_number(voltage_rms, "Voltage")
    current = _positive_number(current_rms, "Current")
    apparent = voltage * current
    if not math.isfinite(apparent) or apparent <= 0:
        raise ValueError("Apparent power is outside the supported numeric range.")
    active = apparent * factor
    reactive_magnitude = apparent * math.sqrt((1 - factor) * (1 + factor))
    reactive = (
        reactive_magnitude if direction == "lagging" else -reactive_magnitude
    )
    formula = (
        "φ = ±cos⁻¹(PF); P = V x I x PF; "
        "Q = ±V x I x sin(|φ|); S = V x I"
    )
    steps = (
        f"|φ| = cos⁻¹({factor:.6g}) = {phase_magnitude:.6g}°",
        f"Direction = {direction}; φ = {phase:.6g}°",
        f"P = {apparent:.6g} VA x {factor:.6g} = {active:.6g} W",
        f"Q = {reactive:.6g} VAR",
        f"S = V x I = {apparent:.6g} VA",
    )
    return _make_result(active, reactive, apparent, formula, steps)


def calculate_ac_power_from_pqs(
    active_power: object | None = None,
    reactive_power: object | None = None,
    apparent_power: object | None = None,
    reactive_direction: str = "Inductive",
) -> ACPowerResult:
    """Solve AC power quantities from any valid pair among P, Q, and S."""
    supplied = {
        "P": active_power is not None and str(active_power).strip() != "",
        "Q": reactive_power is not None and str(reactive_power).strip() != "",
        "S": apparent_power is not None and str(apparent_power).strip() != "",
    }
    known = [name for name, present in supplied.items() if present]
    if len(known) < 2:
        raise ValueError("Enter at least two of P, Q, and S.")
    p = _finite_number(active_power, "Active power") if supplied["P"] else None
    q = _finite_number(reactive_power, "Reactive power") if supplied["Q"] else None
    s = _finite_number(apparent_power, "Apparent power") if supplied["S"] else None

    if p is not None and p < 0:
        raise ValueError("Active power must be zero or greater for a load.")
    if s is not None and s <= 0:
        raise ValueError("Apparent power must be greater than zero.")

    if p is not None and q is not None and s is not None:
        if p > s or abs(q) > s:
            raise ValueError("P and |Q| cannot exceed apparent power S.")
        expected = math.hypot(p, q)
        if not math.isclose(s, expected, rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError("P, Q, and S are inconsistent: S must equal √(P² + Q²).")
        formula = "S = √(P² + Q²); PF = P/S; φ = atan2(Q, P)"
        steps = (
            f"S = √({p:.6g}² + {q:.6g}²) = {expected:.6g} VA",
            f"PF = {p:.6g}/{s:.6g} = {p / s:.6g}",
            f"φ = atan2({q:.6g}, {p:.6g}) = {math.degrees(math.atan2(q, p)):.6g}°",
        )
        return _make_result(p, q, s, formula, steps)

    if p is not None and q is not None:
        s = math.hypot(p, q)
        if s <= 0:
            raise ValueError("Apparent power must be greater than zero.")
        formula = "S = √(P² + Q²); PF = P/S; φ = atan2(Q, P)"
        steps = (
            f"S = √({p:.6g}² + {q:.6g}²) = {s:.6g} VA",
            f"PF = P/S = {p / s:.6g}",
            f"φ = atan2(Q, P) = {math.degrees(math.atan2(q, p)):.6g}°",
        )
        return _make_result(p, q, s, formula, steps)

    if p is not None and s is not None:
        if p > s:
            raise ValueError("Active power cannot exceed apparent power.")
        reactive_magnitude = math.sqrt(s - p) * math.sqrt(s + p)
        if not isinstance(reactive_direction, str):
            raise ValueError("Choose Inductive or Capacitive for reactive direction.")
        direction = reactive_direction.strip().lower()
        if direction not in ("inductive", "capacitive"):
            raise ValueError("Choose Inductive or Capacitive for reactive direction.")
        q = (
            reactive_magnitude
            if direction == "inductive"
            else -reactive_magnitude
        )
        formula = "Q = ±√(S² - P²); PF = P/S; φ = atan2(Q, P)"
        steps = (
            f"|Q| = √({s:.6g}² - {p:.6g}²) = {reactive_magnitude:.6g} VAR",
            f"Q = {q:.6g} VAR ({direction})",
            f"PF = P/S = {p / s:.6g}",
        )
        return _make_result(p, q, s, formula, steps)

    if q is not None and s is not None:
        if abs(q) > s:
            raise ValueError("Reactive power magnitude cannot exceed apparent power.")
        p = math.sqrt(s - abs(q)) * math.sqrt(s + abs(q))
        formula = "P = √(S² - Q²); PF = P/S; φ = atan2(Q, P)"
        steps = (
            f"P = √({s:.6g}² - {q:.6g}²) = {p:.6g} W",
            f"PF = P/S = {p / s:.6g}",
            f"φ = atan2(Q, P) = {math.degrees(math.atan2(q, p)):.6g}°",
        )
        return _make_result(p, q, s, formula, steps)

    raise ValueError("Enter a supported pair of P, Q, and S values.")
