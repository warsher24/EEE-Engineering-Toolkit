# EEE Engineering Toolkit

EEE Engineering Toolkit is a lightweight desktop application for common
electrical engineering calculations. Version 2.2 includes the original
Ohm's law, electrical power, and resistor-network tools, AC reactance and RLC
analysis, RMS AC power, complex impedance, and voltage/current phasors.
Version 2.2.1 adds AC power-factor input mode and refines power-triangle
presentation and validation.

## Features

- Dark navy desktop interface with sidebar navigation and resizable pages.
- Ohm's law solver for voltage, current, and resistance, with formulas and
  calculation steps.
- Electrical power solver for power, voltage, and current.
- Series and parallel equivalent resistance for multiple resistors.
- AC inductive and capacitive reactance, series RLC characteristics, and
  series resonance calculations.
- Single-phase AC active, reactive, and apparent power from RMS voltage,
  current, and phase angle or power factor (0 to 1), with leading/lagging
  selection, or from supported P/Q/S combinations.
- Power-factor identification for unity, lagging/inductive, and
  leading/capacitive loads, with a signed power-triangle diagram.
- Series and parallel complex impedance for multiple resistors, inductors,
  and capacitors; rectangular and polar results.
- Voltage/current phasor calculations and a labelled Canvas phasor diagram.
- Unit conversion for V/mV/kV, A/mA/µA, Ω/kΩ/MΩ, and W/mW/kW.
- Formula library with equation meanings and units.
- Local calculation history with result details and a clear-history action.
- Input validation, compact number formatting, clear/reset controls, and
  copy-result buttons.
- Standard-library implementation; no third-party packages are required.

## Technologies

- Python 3.13
- Tkinter and ttk
- Python standard library (`json`, `math`, `pathlib`, `unittest`, and others)

## Install and run

Install Python 3.13 with Tk support, then run from the project directory:

```powershell
python main.py
```

Run the automated tests:

```powershell
python -m unittest discover -v
```

## Project structure

```text
EEE-Engineering-Toolkit/
├── eee_toolkit/
│   ├── __init__.py
│   ├── ac_analysis.py
│   ├── ac_power.py
│   ├── calculations.py
│   ├── gui.py
│   ├── history.py
│   ├── impedance.py
│   ├── phasors.py
│   └── units.py
├── tests/
│   ├── __init__.py
│   ├── test_ac_analysis.py
│   ├── test_ac_power.py
│   ├── test_calculations.py
│   ├── test_history.py
│   ├── test_impedance.py
│   ├── test_phasors.py
│   ├── test_navigation.py
│   └── test_units.py
├── main.py
└── README.md
```

Calculation and conversion functions are independent of Tkinter, and the
history store uses a local JSON file. On Windows, history is saved under
`%LOCALAPPDATA%\EEE Engineering Toolkit\history.json`; if that environment
variable is unavailable, the application uses
`~\.eee_engineering_toolkit\history.json`.

## Example calculations

### Ohm's law

Given a current of `2 A` and a resistance of `10 Ω`, choose **Voltage**:

```text
V = I x R
V = 2 A x 10 Ω
V = 20 V
```

### Electrical power

Given `12 V` and `2 A`, choose **Power**:

```text
P = V x I
P = 12 V x 2 A
P = 24 W
```

### Parallel resistance

Given `6 Ω` and `3 Ω`:

```text
1 / R_total = 1/6 + 1/3
R_total = 2 Ω
```

### Single-phase AC power

For `230 V RMS`, `10 A RMS`, and a `60°` lagging phase angle:

```text
P = 230 x 10 x cos(60°) = 1,150 W
Q = 230 x 10 x sin(60°) ≈ 1,992 VAR (inductive / lagging)
S = 230 x 10 = 2,300 VA
PF = P/S = 0.5
```

In the **AC Power Analysis** page, enter RMS values and phase, or select a
**Phase Angle** or **Power Factor** input mode. Power factor accepts values
from 0 to 1; select leading or lagging to set the sign of the calculated phase
angle and reactive power. Alternatively, select a known pair from P, Q, and S.
For P and S, choose inductive or capacitive direction because the sign of Q
cannot be inferred from those two values alone.

### Complex impedance and phasors

At `50 Hz`, a `10 Ω` resistor in series with a `0.1 H` inductor has:

```text
ZR = 10 Ω
ZL = j(2π x 50 x 0.1) ≈ j31.416 Ω
Ztotal ≈ 10 + j31.416 Ω
```

The **Impedance & Phasors** page accepts comma-separated component values for
series or parallel networks. It also draws voltage as the 0° phasor reference;
positive voltage-current phase means current lags, while negative phase means
current leads.
