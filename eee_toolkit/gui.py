"""Tkinter user interface for EEE Engineering Toolkit."""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from . import __version__
from .ac_analysis import (
    calculate_capacitive_reactance,
    calculate_inductive_reactance,
    calculate_resonant_frequency,
    calculate_series_rlc,
    format_net_reactance,
    format_phase_angle,
    format_power_factor,
)
from .ac_power import (
    ACPowerResult,
    calculate_ac_power_from_pqs,
    calculate_ac_power_from_vi_power_factor,
    calculate_ac_power_from_vi_phase,
)
from .calculations import (
    CalculationResult,
    calculate_electrical_power,
    calculate_ohms_law,
    calculate_resistance_network,
    format_number,
)
from .history import HistoryEntry, HistoryStore
from .impedance import calculate_total_impedance
from .phasors import (
    PhasorResult,
    calculate_visual_phasor_geometry,
    calculate_voltage_current_phasors,
)
from .units import UNIT_FACTORS, convert_units


APP_NAME = "EEE Engineering Toolkit"
NAVIGATION_ITEMS = (
    "Dashboard",
    "Ohm's Law",
    "Electrical Power",
    "Resistance Networks",
    "Unit Converter",
    "AC Circuit Analysis",
    "AC Power Analysis",
    "Impedance & Phasors",
    "Formula Library",
    "Calculation History",
)

COLORS = {
    "background": "#0B1120",
    "sidebar": "#0D1728",
    "surface": "#111E32",
    "surface_alt": "#17263C",
    "border": "#243650",
    "text": "#E5EDF8",
    "muted": "#92A4BC",
    "blue": "#3182F6",
    "cyan": "#42D6E8",
    "green": "#33D6A6",
    "red": "#FF7185",
}

FORMULAS = (
    ("Ohm's law: voltage", "V = I x R", "Voltage = current x resistance (V, A, Ω)."),
    ("Ohm's law: current", "I = V / R", "Current = voltage / resistance (A, V, Ω)."),
    ("Ohm's law: resistance", "R = V / I", "Resistance = voltage / current (Ω, V, A)."),
    ("Electrical power", "P = V x I", "Power = voltage x current (W, V, A)."),
    ("Power in a resistor", "P = I²R = V²/R", "Equivalent power relationships for a resistive load (W)."),
    ("Series resistance", "R_total = ΣR", "Add the resistance of each series component (Ω)."),
    ("Parallel resistance", "1/R_total = Σ(1/R)", "Add reciprocal resistances, then take the reciprocal (Ω)."),
    ("Electrical charge", "Q = I x t", "Charge = current x time (C, A, s)."),
    ("Electrical energy", "E = P x t", "Energy = power x time (J, W, s)."),
    ("Frequency and period", "f = 1 / T", "Frequency is the reciprocal of period (Hz, s)."),
    ("Inductive reactance", "XL = 2πfL", "Opposition of an inductor to AC (Ω, Hz, H)."),
    ("Capacitive reactance", "XC = 1/(2πfC)", "Opposition of a capacitor to AC (Ω, Hz, F)."),
    ("Series RLC impedance", "Z = √(R² + (XL - XC)²)", "Magnitude of total series impedance (Ω)."),
    ("Series RLC phase", "φ = tan⁻¹((XL - XC)/R)", "Phase angle between voltage and current (degrees)."),
    ("Series RLC power factor", "PF = R/Z", "Ratio of resistance to impedance (dimensionless)."),
    ("Series resonance", "fr = 1/(2π√(LC))", "Frequency where inductive and capacitive reactance cancel (Hz)."),
    ("AC active power", "P = V x I x cos(φ)", "Real power consumed by a single-phase load (W)."),
    ("AC reactive power", "Q = V x I x sin(φ)", "Reactive exchange; positive is inductive, negative is capacitive (VAR)."),
    ("AC apparent power", "S = V x I = √(P² + Q²)", "RMS voltage-current product / power triangle hypotenuse (VA)."),
    ("AC power factor", "PF = P/S = cos(φ)", "Unity in phase; lagging for inductive loads; leading for capacitive loads."),
    ("Resistor impedance", "ZR = R", "Real-valued resistance in ohms (Ω)."),
    ("Inductor impedance", "ZL = j2πfL", "Positive imaginary reactance in ohms (Ω)."),
    ("Capacitor impedance", "ZC = 1/(j2πfC)", "Negative imaginary reactance in ohms (Ω)."),
    ("Series impedance", "Z = ΣZn", "Add element impedances as complex quantities (Ω)."),
    ("Parallel impedance", "1/Z = Σ(1/Zn)", "Add element admittances, then take the reciprocal (Ω)."),
)


class EngineeringToolkit(tk.Tk):
    """Main application window and page navigation."""

    def __init__(self, history: HistoryStore | None = None) -> None:
        super().__init__()
        self.title(f"{APP_NAME} | Version {__version__}")
        self.geometry("1180x780")
        self.minsize(940, 650)
        self.configure(background=COLORS["background"])
        self.history = history or HistoryStore()
        self._result_labels: dict[str, ttk.Label] = {}
        self._style_widgets()
        self._build_shell()
        self._build_pages()
        self.show_page("Dashboard")

    def _style_widgets(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "TFrame",
            background=COLORS["background"],
        )
        style.configure(
            "Surface.TFrame",
            background=COLORS["surface"],
        )
        style.configure(
            "TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Muted.TLabel",
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "CardTitle.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("Segoe UI Semibold", 12),
        )
        style.configure(
            "Surface.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Surface.Muted.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Heading.TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("Segoe UI Semibold", 22),
        )
        style.configure(
            "Result.TLabel",
            background=COLORS["surface_alt"],
            foreground=COLORS["cyan"],
            font=("Segoe UI Semibold", 19),
        )
        style.configure(
            "Surface.Result.TLabel",
            background=COLORS["surface_alt"],
            foreground=COLORS["cyan"],
            font=("Segoe UI Semibold", 19),
        )
        style.configure(
            "TEntry",
            fieldbackground=COLORS["surface_alt"],
            foreground=COLORS["text"],
            insertcolor=COLORS["text"],
            padding=9,
            bordercolor=COLORS["border"],
        )
        style.configure(
            "TCombobox",
            fieldbackground=COLORS["surface_alt"],
            background=COLORS["surface_alt"],
            foreground=COLORS["text"],
            arrowcolor=COLORS["cyan"],
            padding=8,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["surface_alt"])],
            foreground=[("readonly", COLORS["text"])],
        )
        style.configure(
            "Primary.TButton",
            background=COLORS["blue"],
            foreground="#FFFFFF",
            padding=(16, 10),
            font=("Segoe UI Semibold", 10),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", "#4D94FF")])
        style.configure(
            "Secondary.TButton",
            background=COLORS["surface_alt"],
            foreground=COLORS["text"],
            padding=(14, 9),
            font=("Segoe UI Semibold", 9),
            borderwidth=0,
        )
        style.map("Secondary.TButton", background=[("active", COLORS["border"])])
        style.configure(
            "Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["surface_alt"],
            foreground=COLORS["muted"],
            font=("Segoe UI Semibold", 9),
            padding=9,
            borderwidth=0,
        )
        style.map(
            "Treeview",
            background=[("selected", "#1D4776")],
            foreground=[("selected", "#FFFFFF")],
        )

    def _build_shell(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = tk.Frame(
            self, bg=COLORS["sidebar"], width=236, highlightthickness=0
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        brand = tk.Frame(self.sidebar, bg=COLORS["sidebar"])
        brand.pack(fill="x", padx=22, pady=(27, 30))
        tk.Label(
            brand,
            text="EEE",
            bg=COLORS["sidebar"],
            fg=COLORS["cyan"],
            font=("Segoe UI Semibold", 25),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="ENGINEERING TOOLKIT",
            bg=COLORS["sidebar"],
            fg=COLORS["text"],
            font=("Segoe UI Semibold", 9),
        ).pack(anchor="w", pady=(1, 0))
        tk.Label(
            brand,
            text=f"VERSION {__version__}",
            bg=COLORS["sidebar"],
            fg=COLORS["muted"],
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(5, 0))

        tk.Label(
            self.sidebar,
            text="WORKSPACE",
            bg=COLORS["sidebar"],
            fg=COLORS["muted"],
            font=("Segoe UI Semibold", 8),
        ).pack(anchor="w", padx=24, pady=(0, 9))
        self.navigation: dict[str, tk.Button] = {}
        for item in NAVIGATION_ITEMS:
            button = tk.Button(
                self.sidebar,
                text=f"  {item}",
                anchor="w",
                padx=13,
                pady=10,
                bg=COLORS["sidebar"],
                fg=COLORS["muted"],
                activebackground=COLORS["surface_alt"],
                activeforeground=COLORS["text"],
                relief="flat",
                borderwidth=0,
                font=("Segoe UI", 10),
                cursor="hand2",
                command=lambda page=item: self.show_page(page),
            )
            button.pack(fill="x", padx=12, pady=2)
            self.navigation[item] = button

        tk.Label(
            self.sidebar,
            text="ENGINEERING  •  v2.0",
            bg=COLORS["sidebar"],
            fg=COLORS["muted"],
            font=("Segoe UI", 8),
        ).pack(side="bottom", anchor="w", padx=24, pady=19)

        self.main_area = ttk.Frame(self, padding=(30, 24, 30, 26))
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(self.main_area)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 23))
        header.grid_columnconfigure(0, weight=1)
        self.page_title = ttk.Label(header, text="", style="Heading.TLabel")
        self.page_title.grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="ELECTRICAL ENGINEERING  /  WORKSPACE",
            style="Muted.TLabel",
        ).grid(row=0, column=1, sticky="e")
        self.page_host = ttk.Frame(self.main_area)
        self.page_host.grid(row=1, column=0, sticky="nsew")
        self.page_host.grid_columnconfigure(0, weight=1)
        self.page_host.grid_rowconfigure(0, weight=1)

    def _build_pages(self) -> None:
        self.pages: dict[str, ttk.Frame] = {
            "Dashboard": self._build_dashboard(),
            "Ohm's Law": self._build_calculator_page(
                "Ohm's Law",
                "Calculate voltage, current, or resistance from the other two values.",
                ("Voltage", "Current", "Resistance"),
                ("V", "A", "Ω"),
                ("Voltage", "Current", "Resistance"),
                calculate_ohms_law,
            ),
            "Electrical Power": self._build_calculator_page(
                "Electrical Power",
                "Solve the power relationship P = V x I.",
                ("Power", "Voltage", "Current"),
                ("W", "V", "A"),
                ("Power", "Voltage", "Current"),
                calculate_electrical_power,
            ),
            "Resistance Networks": self._build_resistance_page(),
            "Unit Converter": self._build_converter_page(),
            "AC Circuit Analysis": self._build_ac_analysis_page(),
            "AC Power Analysis": self._build_ac_power_page(),
            "Impedance & Phasors": self._build_impedance_phasor_page(),
            "Formula Library": self._build_formula_page(),
            "Calculation History": self._build_history_page(),
        }

    def show_page(self, name: str) -> None:
        if name not in self.pages:
            raise ValueError(f"Unknown page: {name}")
        self.pages[name].tkraise()
        self.page_title.configure(text=name)
        for item, button in self.navigation.items():
            selected = item == name
            button.configure(
                bg=COLORS["surface_alt"] if selected else COLORS["sidebar"],
                fg=COLORS["cyan"] if selected else COLORS["muted"],
                font=("Segoe UI Semibold" if selected else "Segoe UI", 10),
            )
        if name in ("Dashboard", "Calculation History"):
            self._refresh_history_views()

    def _panel(self, parent: tk.Misc, title: str) -> ttk.Frame:
        panel = ttk.Frame(parent, style="Surface.TFrame", padding=20)
        tk.Label(
            panel,
            text=title,
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=("Segoe UI Semibold", 12),
        ).pack(anchor="w", pady=(0, 14))
        return panel

    def _page_intro(self, parent: tk.Misc, text: str) -> ttk.Label:
        label = ttk.Label(parent, text=text, style="Muted.TLabel")
        label.pack(anchor="w", pady=(0, 18))
        return label

    def _build_dashboard(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(3, weight=1)

        welcome = tk.Frame(page, bg=COLORS["surface"], padx=24, pady=22)
        welcome.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        tk.Label(
            welcome,
            text="Welcome to your engineering workspace",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=("Segoe UI Semibold", 19),
        ).pack(anchor="w")
        tk.Label(
            welcome,
            text="Solve everyday electrical problems with clear formulas and working.",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(8, 0))

        metrics = ttk.Frame(page)
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        metrics.grid_columnconfigure((0, 1, 2), weight=1, uniform="metric")
        for column, (value, label, accent) in enumerate(
            (
                ("09", "ENGINEERING TOOLS", COLORS["cyan"]),
                ("07", "CALCULATOR MODULES", COLORS["blue"]),
                (str(len(self.history.entries)), "SAVED CALCULATIONS", COLORS["green"]),
            )
        ):
            card = tk.Frame(
                metrics, bg=COLORS["surface"], padx=18, pady=14
            )
            card.grid(row=0, column=column, sticky="ew", padx=(0, 12) if column < 2 else 0)
            tk.Label(
                card,
                text=value,
                bg=COLORS["surface"],
                fg=accent,
                font=("Segoe UI Semibold", 23),
            ).pack(anchor="w")
            tk.Label(
                card,
                text=label,
                bg=COLORS["surface"],
                fg=COLORS["muted"],
                font=("Segoe UI Semibold", 8),
            ).pack(anchor="w", pady=(3, 0))
            if column == 2:
                self.history_metric = card.winfo_children()[0]

        section = ttk.Frame(page)
        section.grid(row=2, column=0, sticky="ew", pady=(0, 18))
        ttk.Label(section, text="QUICK ACCESS", style="Muted.TLabel").pack(
            anchor="w", pady=(0, 10)
        )
        shortcuts = ttk.Frame(section)
        shortcuts.pack(fill="x")
        shortcuts.grid_columnconfigure((0, 1, 2), weight=1, uniform="shortcut")
        for index, (label, destination, hint) in enumerate(
            (
                ("Ohm's Law", "Ohm's Law", "Voltage • current • resistance"),
                ("Electrical Power", "Electrical Power", "Power • voltage • current"),
                ("Resistance Networks", "Resistance Networks", "Series and parallel"),
                ("Unit Converter", "Unit Converter", "Common SI prefixes"),
                ("AC Circuit Analysis", "AC Circuit Analysis", "Reactance • RLC • resonance"),
                ("AC Power Analysis", "AC Power Analysis", "Power • PF • triangle"),
                ("Impedance & Phasors", "Impedance & Phasors", "Complex networks • phasors"),
                ("Formula Library", "Formula Library", "Reference equations"),
                ("Calculation History", "Calculation History", "Recent results"),
            )
        ):
            shortcut = tk.Button(
                shortcuts,
                text=f"{label}\n{hint}",
                command=lambda target=destination: self.show_page(target),
                anchor="w",
                justify="left",
                padx=15,
                pady=13,
                bg=COLORS["surface"],
                fg=COLORS["text"],
                activebackground=COLORS["surface_alt"],
                activeforeground=COLORS["cyan"],
                relief="flat",
                borderwidth=0,
                font=("Segoe UI Semibold", 10),
                cursor="hand2",
            )
            shortcut.grid(
                row=index // 3,
                column=index % 3,
                sticky="ew",
                padx=(0, 10) if index % 3 != 2 else 0,
                pady=(0, 10),
            )

        recent_panel = self._panel(page, "Recent calculations")
        recent_panel.grid(row=3, column=0, sticky="nsew")
        self.recent_tree = self._create_history_tree(recent_panel, compact=True)
        self.recent_tree.pack(fill="both", expand=True)
        return page

    def _build_calculator_page(
        self,
        name: str,
        description: str,
        field_names: tuple[str, ...],
        units: tuple[str, ...],
        choices: tuple[str, ...],
        calculate: Callable[[str, dict[str, str]], CalculationResult],
    ) -> ttk.Frame:
        page = ttk.Frame(self.page_host, padding=(0, 0, 0, 8))
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        self._page_intro(page, description)
        layout = ttk.Frame(page)
        layout.pack(fill="x", anchor="n")
        layout.grid_columnconfigure(0, weight=3)
        layout.grid_columnconfigure(1, weight=2)

        input_panel = self._panel(layout, "INPUT PARAMETERS")
        input_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        entry_vars: dict[str, tk.StringVar] = {}
        for index, (field, unit) in enumerate(zip(field_names, units)):
            row = ttk.Frame(input_panel, style="Surface.TFrame")
            row.pack(fill="x", pady=(0, 12))
            ttk.Label(
                row, text=f"{field} ({unit})", style="Surface.TLabel"
            ).pack(anchor="w", pady=(0, 5))
            variable = tk.StringVar()
            entry = ttk.Entry(row, textvariable=variable)
            entry.pack(fill="x")
            entry_vars[field] = variable

        ttk.Label(
            input_panel, text="Value to solve", style="Surface.TLabel"
        ).pack(anchor="w", pady=(2, 5))
        choice = tk.StringVar(value=choices[0])
        ttk.Combobox(
            input_panel,
            textvariable=choice,
            values=choices,
            state="readonly",
        ).pack(fill="x", pady=(0, 15))

        actions = ttk.Frame(input_panel, style="Surface.TFrame")
        actions.pack(fill="x")
        result_label = ttk.Label(
            input_panel,
            text="Your result will appear here",
            style="Surface.Result.TLabel",
            padding=(13, 14),
        )
        result_label.pack(fill="x", pady=(17, 0))
        self._result_labels[name] = result_label
        formula_label = ttk.Label(
            input_panel,
            text="Formula: —",
            style="Surface.Muted.TLabel",
            wraplength=430,
        )
        formula_label.pack(anchor="w", pady=(13, 2))
        steps_label = ttk.Label(
            input_panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=430,
            justify="left",
        )
        steps_label.pack(anchor="w", pady=(5, 0))

        def perform_calculation() -> None:
            try:
                result = calculate(
                    choice.get(), {key: value.get() for key, value in entry_vars.items()}
                )
                result_label.configure(
                    text=f"{format_number(result.value)} {result.unit}"
                )
                formula_label.configure(text=f"Formula: {result.formula}")
                steps_label.configure(text="Working\n" + "\n".join(result.steps))
                self._record_result(name, result)
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror("History could not be saved", str(error), parent=self)

        ttk.Button(
            actions,
            text="CALCULATE",
            style="Primary.TButton",
            command=perform_calculation,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="CLEAR",
            style="Secondary.TButton",
            command=lambda: self._clear_entries(entry_vars, result_label, formula_label, steps_label),
        ).pack(side="left", padx=(9, 0))
        ttk.Button(
            actions,
            text="COPY RESULT",
            style="Secondary.TButton",
            command=lambda: self._copy_text(result_label.cget("text")),
        ).pack(side="left", padx=(9, 0))

        guide = self._panel(layout, "FORMULA & METHOD")
        guide.grid(row=0, column=1, sticky="nsew")
        ttk.Label(
            guide,
            text=(
                "Enter the two known quantities and choose the value to solve. "
                "All known values must be finite and greater than zero."
            ),
            style="Surface.Muted.TLabel",
            wraplength=250,
            justify="left",
        ).pack(anchor="w")
        ttk.Label(
            guide,
            text={
                "Ohm's Law": "V = I x R\nI = V / R\nR = V / I",
                "Electrical Power": "P = V x I\nV = P / I\nI = P / V",
            }[name],
            style="CardTitle.TLabel",
            justify="left",
        ).pack(anchor="w", pady=(20, 0))
        return page

    def _build_resistance_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        self._page_intro(
            page,
            "Find the equivalent resistance of a series or parallel resistor network.",
        )
        layout = ttk.Frame(page)
        layout.pack(fill="x", anchor="n")
        layout.grid_columnconfigure(0, weight=3)
        layout.grid_columnconfigure(1, weight=2)

        panel = self._panel(layout, "RESISTOR VALUES")
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        ttk.Label(
            panel,
            text="Enter resistance values in ohms, separated by commas.",
            style="Surface.Muted.TLabel",
        ).pack(anchor="w", pady=(0, 10))
        resistor_values = tk.StringVar()
        ttk.Entry(panel, textvariable=resistor_values).pack(fill="x", pady=(0, 15))
        result_label = ttk.Label(
            panel,
            text="Your result will appear here",
            style="Surface.Result.TLabel",
            padding=13,
        )
        result_label.pack(fill="x", pady=(17, 0))
        self._result_labels["Resistance Networks"] = result_label
        formula_label = ttk.Label(
            panel, text="Method: —", style="Surface.Muted.TLabel"
        )
        formula_label.pack(anchor="w", pady=(12, 0))
        steps_label = ttk.Label(
            panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=480,
            justify="left",
        )
        steps_label.pack(anchor="w", pady=(6, 0))

        def perform(mode: str) -> None:
            try:
                raw_values = resistor_values.get().split(",")
                result = calculate_resistance_network(raw_values, mode)
                result_label.configure(text=f"{format_number(result.value)} Ω")
                formula_label.configure(text=f"Method: {result.formula}")
                steps_label.configure(text="Working\n" + "\n".join(result.steps))
                self._record_result(f"{mode} resistance", result)
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror("History could not be saved", str(error), parent=self)

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.pack(fill="x", pady=(14, 0))
        ttk.Button(
            actions,
            text="SERIES",
            style="Primary.TButton",
            command=lambda: perform("Series"),
        ).pack(side="left")
        ttk.Button(
            actions,
            text="PARALLEL",
            style="Primary.TButton",
            command=lambda: perform("Parallel"),
        ).pack(side="left", padx=(9, 0))
        ttk.Button(
            actions,
            text="CLEAR",
            style="Secondary.TButton",
            command=lambda: self._clear_network(
                resistor_values, result_label, formula_label, steps_label
            ),
        ).pack(side="left", padx=(9, 0))
        ttk.Button(
            actions,
            text="COPY RESULT",
            style="Secondary.TButton",
            command=lambda: self._copy_text(result_label.cget("text")),
        ).pack(side="left", padx=(9, 0))

        guide = self._panel(layout, "NETWORK METHODS")
        guide.grid(row=0, column=1, sticky="nsew")
        ttk.Label(
            guide,
            text="Series",
            style="CardTitle.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            guide,
            text="R_total = R1 + R2 + ... + Rn",
            style="Surface.Muted.TLabel",
        ).pack(anchor="w", pady=(4, 17))
        ttk.Label(guide, text="Parallel", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            guide,
            text="1 / R_total = 1/R1 + 1/R2 + ... + 1/Rn",
            style="Surface.Muted.TLabel",
            wraplength=245,
        ).pack(anchor="w", pady=(4, 0))
        return page

    def _build_converter_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        self._page_intro(
            page, "Convert between voltage, current, resistance, and power units."
        )
        layout = ttk.Frame(page)
        layout.pack(fill="x", anchor="n")
        layout.grid_columnconfigure(0, weight=3)
        layout.grid_columnconfigure(1, weight=2)
        panel = self._panel(layout, "CONVERSION")
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        value_var = tk.StringVar()
        from_var = tk.StringVar(value="V")
        to_var = tk.StringVar(value="mV")
        ttk.Label(panel, text="Value", style="Surface.TLabel").pack(
            anchor="w", pady=(0, 5)
        )
        ttk.Entry(panel, textvariable=value_var).pack(fill="x", pady=(0, 14))
        unit_row = ttk.Frame(panel, style="Surface.TFrame")
        unit_row.pack(fill="x")
        unit_row.grid_columnconfigure((0, 1), weight=1)
        ttk.Label(unit_row, text="From", style="Surface.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 5)
        )
        ttk.Label(unit_row, text="To", style="Surface.TLabel").grid(
            row=0, column=1, sticky="w", pady=(0, 5)
        )
        units = tuple(UNIT_FACTORS)
        ttk.Combobox(
            unit_row, textvariable=from_var, values=units, state="readonly"
        ).grid(row=1, column=0, sticky="ew", padx=(0, 8))
        ttk.Combobox(
            unit_row, textvariable=to_var, values=units, state="readonly"
        ).grid(row=1, column=1, sticky="ew", padx=(8, 0))
        result_label = ttk.Label(
            panel,
            text="Converted value will appear here",
            style="Surface.Result.TLabel",
            padding=13,
        )
        result_label.pack(fill="x", pady=(18, 0))
        self._result_labels["Unit Converter"] = result_label
        converter_formula = ttk.Label(
            panel, text="", style="Surface.Muted.TLabel"
        )
        converter_formula.pack(anchor="w", pady=(12, 0))

        def perform_conversion() -> None:
            try:
                value = convert_units(value_var.get(), from_var.get(), to_var.get())
                text = f"{format_number(value)} {to_var.get()}"
                result_label.configure(text=text)
                converter_formula.configure(
                    text=f"{value_var.get().strip()} {from_var.get()} = {text}"
                )
                self._record_result(
                    "Unit conversion",
                    CalculationResult(
                        value,
                        to_var.get(),
                        f"{from_var.get()} to {to_var.get()}",
                        (f"{value_var.get().strip()} {from_var.get()} = {text}",),
                    ),
                )
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror("History could not be saved", str(error), parent=self)

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.pack(fill="x", pady=(15, 0))
        ttk.Button(
            actions,
            text="CONVERT",
            style="Primary.TButton",
            command=perform_conversion,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="CLEAR",
            style="Secondary.TButton",
            command=lambda: self._clear_converter(value_var, result_label, converter_formula),
        ).pack(side="left", padx=(9, 0))
        ttk.Button(
            actions,
            text="COPY RESULT",
            style="Secondary.TButton",
            command=lambda: self._copy_text(result_label.cget("text")),
        ).pack(side="left", padx=(9, 0))

        guide = self._panel(layout, "SUPPORTED UNITS")
        guide.grid(row=0, column=1, sticky="nsew")
        for dimension, labels in (
            ("Voltage", "V  •  mV  •  kV"),
            ("Current", "A  •  mA  •  µA"),
            ("Resistance", "Ω  •  kΩ  •  MΩ"),
            ("Power", "W  •  mW  •  kW"),
        ):
            ttk.Label(guide, text=dimension, style="CardTitle.TLabel").pack(
                anchor="w", pady=(0, 3)
            )
            ttk.Label(guide, text=labels, style="Surface.Muted.TLabel").pack(
                anchor="w", pady=(0, 14)
            )
        return page

    def _build_ac_analysis_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        ttk.Label(
            page,
            text="Analyze reactance, impedance, phase, power factor, and resonance.",
            style="Muted.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 14))

        scroll_host = ttk.Frame(page)
        scroll_host.grid(row=1, column=0, sticky="nsew")
        scroll_host.grid_columnconfigure(0, weight=1)
        scroll_host.grid_rowconfigure(0, weight=1)
        canvas = tk.Canvas(
            scroll_host,
            background=COLORS["background"],
            highlightthickness=0,
        )
        scrollbar = ttk.Scrollbar(
            scroll_host, orient="vertical", command=canvas.yview
        )
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        content = ttk.Frame(canvas)
        content_window = canvas.create_window(
            (0, 0), window=content, anchor="nw"
        )
        content.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(content_window, width=event.width),
        )
        content.grid_columnconfigure((0, 1), weight=1, uniform="ac_panel")

        inductive_panel = self._panel(content, "INDUCTIVE REACTANCE")
        inductive_panel.grid(
            row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 16)
        )
        self._build_reactance_panel(inductive_panel, inductive=True)

        capacitive_panel = self._panel(content, "CAPACITIVE REACTANCE")
        capacitive_panel.grid(
            row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 16)
        )
        self._build_reactance_panel(capacitive_panel, inductive=False)

        rlc_panel = self._panel(content, "SERIES RLC ANALYSIS")
        rlc_panel.grid(
            row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 16)
        )
        self._build_rlc_panel(rlc_panel)

        resonance_panel = self._panel(content, "SERIES RESONANCE")
        resonance_panel.grid(
            row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 16)
        )
        self._build_resonance_panel(resonance_panel)
        return page

    def _ac_input(
        self,
        parent: tk.Misc,
        label: str,
        units: tuple[str, ...] = (),
        default_unit: str = "",
    ) -> tuple[tk.StringVar, tk.StringVar | None]:
        row = ttk.Frame(parent, style="Surface.TFrame")
        row.pack(fill="x", pady=(0, 10))
        ttk.Label(row, text=label, style="Surface.TLabel").pack(
            anchor="w", pady=(0, 4)
        )
        controls = ttk.Frame(row, style="Surface.TFrame")
        controls.pack(fill="x")
        value = tk.StringVar()
        ttk.Entry(controls, textvariable=value).pack(
            side="left", fill="x", expand=True
        )
        if not units:
            return value, None
        unit = tk.StringVar(value=default_unit)
        ttk.Combobox(
            controls,
            textvariable=unit,
            values=units,
            state="readonly",
            width=7,
        ).pack(side="left", padx=(8, 0))
        return value, unit

    def _build_reactance_panel(
        self, panel: ttk.Frame, inductive: bool
    ) -> None:
        frequency, _ = self._ac_input(panel, "Frequency (Hz)")
        if inductive:
            component, component_unit = self._ac_input(
                panel, "Inductance", ("H", "mH"), "H"
            )
            result_name = "Inductive Reactance"
        else:
            component, component_unit = self._ac_input(
                panel, "Capacitance", ("F", "µF"), "F"
            )
            result_name = "Capacitive Reactance"

        result_label = ttk.Label(
            panel,
            text="Reactance will appear here",
            style="Surface.Result.TLabel",
            padding=(11, 10),
        )
        result_label.pack(fill="x", pady=(4, 0))
        formula_label = ttk.Label(
            panel, text="Formula: —", style="Surface.Muted.TLabel", wraplength=430
        )
        formula_label.pack(anchor="w", pady=(10, 0))
        steps_label = ttk.Label(
            panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=430,
            justify="left",
        )
        steps_label.pack(anchor="w", pady=(5, 0))

        def calculate() -> None:
            try:
                if inductive:
                    result = calculate_inductive_reactance(
                        frequency.get(), component.get(), component_unit.get()
                    )
                else:
                    result = calculate_capacitive_reactance(
                        frequency.get(), component.get(), component_unit.get()
                    )
                result_label.configure(
                    text=f"{format_number(result.value)} {result.unit}"
                )
                formula_label.configure(text=f"Formula: {result.formula}")
                steps_label.configure(text="Working\n" + "\n".join(result.steps))
                self._record_result(result_name, result)
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear() -> None:
            frequency.set("")
            component.set("")
            result_label.configure(text="Reactance will appear here")
            formula_label.configure(text="Formula: —")
            steps_label.configure(text="")

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.pack(fill="x", pady=(11, 0))
        ttk.Button(
            actions, text="CALCULATE", style="Primary.TButton", command=calculate
        ).pack(side="left")
        ttk.Button(
            actions, text="CLEAR", style="Secondary.TButton", command=clear
        ).pack(side="left", padx=(9, 0))

    def _build_rlc_panel(self, panel: ttk.Frame) -> None:
        resistance, _ = self._ac_input(panel, "Resistance (Ω)")
        inductance, _ = self._ac_input(panel, "Inductance (H)")
        capacitance, _ = self._ac_input(panel, "Capacitance (F)")
        frequency, _ = self._ac_input(panel, "Frequency (Hz)")

        metrics = ttk.Frame(panel, style="Surface.TFrame")
        metrics.pack(fill="x", pady=(3, 0))
        metric_labels: dict[str, tk.Label] = {}
        metric_units = (
            ("XL", "Inductive reactance", "Ω"),
            ("XC", "Capacitive reactance", "Ω"),
            ("X", "Net reactance", "Ω"),
            ("Z", "Impedance", "Ω"),
            ("Phase", "Phase angle", "°"),
            ("PF", "Power factor", ""),
        )
        for column in range(3):
            metrics.grid_columnconfigure(column, weight=1, uniform="rlc_metric")
        for index, (key, title, unit) in enumerate(metric_units):
            card = tk.Frame(
                metrics, bg=COLORS["surface_alt"], padx=8, pady=8
            )
            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="ew",
                padx=(0, 5) if index % 3 < 2 else 0,
                pady=(0, 5),
            )
            tk.Label(
                card,
                text=title,
                bg=COLORS["surface_alt"],
                fg=COLORS["muted"],
                font=("Segoe UI", 8),
            ).pack(anchor="w")
            metric_labels[key] = tk.Label(
                card,
                text=f"— {unit}".strip(),
                bg=COLORS["surface_alt"],
                fg=COLORS["cyan"],
                font=("Segoe UI Semibold", 12),
            )
            metric_labels[key].pack(anchor="w", pady=(3, 0))

        status_label = ttk.Label(
            panel, text="Circuit type: —", style="Surface.TLabel"
        )
        status_label.pack(anchor="w", pady=(4, 0))
        steps_label = ttk.Label(
            panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=450,
            justify="left",
        )
        steps_label.pack(anchor="w", pady=(7, 0))

        def calculate() -> None:
            try:
                result = calculate_series_rlc(
                    resistance.get(),
                    inductance.get(),
                    capacitance.get(),
                    frequency.get(),
                )
                values = {
                    "XL": (result.inductive_reactance, "Ω"),
                    "XC": (result.capacitive_reactance, "Ω"),
                    "X": (result.net_reactance, "Ω"),
                    "Z": (result.impedance, "Ω"),
                    "Phase": (result.phase_angle_degrees, "°"),
                    "PF": (result.power_factor, ""),
                }
                for key, (value, unit) in values.items():
                    if key == "X":
                        display_value = format_net_reactance(value)
                    elif key == "Phase":
                        display_value = format_phase_angle(value)
                    elif key == "PF":
                        display_value = format_power_factor(value)
                    else:
                        display_value = f"{format_number(value)} {unit}".strip()
                    metric_labels[key].configure(
                        text=display_value
                    )
                status_label.configure(text=f"Circuit type: {result.circuit_type}")
                steps_label.configure(
                    text="Working\n" + "\n".join(result.steps)
                )
                self._record_result(
                    "Series RLC",
                    CalculationResult(
                        result.impedance, "Ω", result.formula, result.steps
                    ),
                )
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear() -> None:
            for variable in (resistance, inductance, capacitance, frequency):
                variable.set("")
            for _key, _title, unit in metric_units:
                metric_labels[_key].configure(text=f"— {unit}".strip())
            status_label.configure(text="Circuit type: —")
            steps_label.configure(text="")

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(
            actions, text="ANALYZE", style="Primary.TButton", command=calculate
        ).pack(side="left")
        ttk.Button(
            actions, text="CLEAR", style="Secondary.TButton", command=clear
        ).pack(side="left", padx=(9, 0))

    def _build_resonance_panel(self, panel: ttk.Frame) -> None:
        inductance, inductance_unit = self._ac_input(
            panel, "Inductance", ("H", "mH"), "H"
        )
        capacitance, capacitance_unit = self._ac_input(
            panel, "Capacitance", ("F", "µF"), "F"
        )
        result_label = ttk.Label(
            panel,
            text="Resonant frequency will appear here",
            style="Surface.Result.TLabel",
            padding=(11, 10),
        )
        result_label.pack(fill="x", pady=(4, 0))
        formula_label = ttk.Label(
            panel, text="Formula: —", style="Surface.Muted.TLabel", wraplength=430
        )
        formula_label.pack(anchor="w", pady=(10, 0))
        steps_label = ttk.Label(
            panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=430,
            justify="left",
        )
        steps_label.pack(anchor="w", pady=(5, 0))

        def calculate() -> None:
            try:
                result = calculate_resonant_frequency(
                    inductance.get(),
                    capacitance.get(),
                    inductance_unit.get(),
                    capacitance_unit.get(),
                )
                result_label.configure(
                    text=f"{format_number(result.value)} {result.unit}"
                )
                formula_label.configure(text=f"Formula: {result.formula}")
                steps_label.configure(text="Working\n" + "\n".join(result.steps))
                self._record_result("Series resonance", result)
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear() -> None:
            inductance.set("")
            capacitance.set("")
            result_label.configure(text="Resonant frequency will appear here")
            formula_label.configure(text="Formula: —")
            steps_label.configure(text="")

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.pack(fill="x", pady=(11, 0))
        ttk.Button(
            actions, text="CALCULATE", style="Primary.TButton", command=calculate
        ).pack(side="left")
        ttk.Button(
            actions, text="CLEAR", style="Secondary.TButton", command=clear
        ).pack(side="left", padx=(9, 0))

    def _build_ac_power_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        ttk.Label(
            page,
            text="Single-phase sinusoidal power from RMS values; positive Q is inductive and lagging.",
            style="Muted.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 14))

        scroll_host = ttk.Frame(page)
        scroll_host.grid(row=1, column=0, sticky="nsew")
        scroll_host.grid_columnconfigure(0, weight=1)
        scroll_host.grid_rowconfigure(0, weight=1)
        page_canvas = tk.Canvas(
            scroll_host, background=COLORS["background"], highlightthickness=0
        )
        page_scrollbar = ttk.Scrollbar(
            scroll_host, orient="vertical", command=page_canvas.yview
        )
        page_canvas.configure(yscrollcommand=page_scrollbar.set)
        page_canvas.grid(row=0, column=0, sticky="nsew")
        page_scrollbar.grid(row=0, column=1, sticky="ns")
        content = ttk.Frame(page_canvas)
        content_window = page_canvas.create_window(
            (0, 0), window=content, anchor="nw"
        )
        content.bind(
            "<Configure>",
            lambda _event: page_canvas.configure(
                scrollregion=page_canvas.bbox("all")
            ),
        )
        page_canvas.bind(
            "<Configure>",
            lambda event: page_canvas.itemconfigure(
                content_window, width=event.width
            ),
        )
        content.grid_columnconfigure((0, 1), weight=1, uniform="ac_power")
        content.grid_rowconfigure(1, weight=1)

        vi_panel = self._panel(content, "VOLTAGE, CURRENT & PHASE")
        vi_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 16))
        voltage = self._ac_input(vi_panel, "Voltage (V RMS)")[0]
        current = self._ac_input(vi_panel, "Current (A RMS)")[0]
        ttk.Label(vi_panel, text="Input mode", style="Surface.TLabel").pack(
            anchor="w", pady=(0, 4)
        )
        input_mode = tk.StringVar(value="Phase Angle")
        input_mode_box = ttk.Combobox(
            vi_panel,
            textvariable=input_mode,
            values=("Phase Angle", "Power Factor"),
            state="readonly",
        )
        input_mode_box.pack(fill="x", pady=(0, 10))
        angle_label = ttk.Label(
            vi_panel,
            text="Voltage-current phase angle φ (degrees)",
            style="Surface.TLabel",
        )
        angle_label.pack(anchor="w", pady=(0, 4))
        angle_value = tk.StringVar()
        ttk.Entry(vi_panel, textvariable=angle_value).pack(fill="x")
        direction_label = ttk.Label(
            vi_panel, text="Power factor direction", style="Surface.TLabel"
        )
        direction = tk.StringVar(value="Lagging")
        direction_box = ttk.Combobox(
            vi_panel,
            textvariable=direction,
            values=("Lagging", "Leading"),
            state="disabled",
        )
        direction_hint = ttk.Label(
            vi_panel,
            text="Positive φ means current lags voltage; negative φ means current leads.",
            style="Surface.Muted.TLabel",
            wraplength=410,
        )

        def update_input_mode(_event: object = None) -> None:
            if input_mode.get() == "Power Factor":
                angle_label.configure(text="Power factor (0 to 1)")
                direction_label.pack(anchor="w", pady=(9, 4))
                direction_box.configure(state="readonly")
                direction_box.pack(fill="x")
                direction_hint.configure(
                    text="Power factor sets |φ| = cos⁻¹(PF). Lagging means current lags voltage; leading means it leads."
                )
            else:
                angle_label.configure(text="Voltage-current phase angle φ (degrees)")
                direction_label.pack_forget()
                direction_box.pack_forget()
                direction_box.configure(state="disabled")
                direction_hint.configure(
                    text="Positive φ means current lags voltage; negative φ means current leads."
                )
            direction_hint.pack(anchor="w", pady=(8, 7))

        input_mode_box.bind("<<ComboboxSelected>>", update_input_mode)
        update_input_mode()
        vi_actions = ttk.Frame(vi_panel, style="Surface.TFrame")
        vi_actions.pack(fill="x", pady=(4, 0))

        pqs_panel = self._panel(content, "POWER QUANTITIES")
        pqs_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 16))
        active = self._ac_input(pqs_panel, "Active power P (W)")[0]
        reactive = self._ac_input(pqs_panel, "Reactive power Q (VAR)")[0]
        apparent = self._ac_input(pqs_panel, "Apparent power S (VA)")[0]
        ttk.Label(
            pqs_panel, text="Known values", style="Surface.TLabel"
        ).pack(anchor="w", pady=(0, 4))
        pqs_mode = tk.StringVar(value="P and Q")
        ttk.Combobox(
            pqs_panel,
            textvariable=pqs_mode,
            values=("P and Q", "P and S", "Q and S", "P, Q and S"),
            state="readonly",
        ).pack(fill="x")
        ttk.Label(
            pqs_panel,
            text="Reactive direction (used when solving Q from P and S)",
            style="Surface.TLabel",
        ).pack(anchor="w", pady=(10, 4))
        reactive_direction = tk.StringVar(value="Inductive")
        ttk.Combobox(
            pqs_panel,
            textvariable=reactive_direction,
            values=("Inductive", "Capacitive"),
            state="readonly",
        ).pack(fill="x")
        pqs_actions = ttk.Frame(pqs_panel, style="Surface.TFrame")
        pqs_actions.pack(fill="x", pady=(14, 0))

        triangle_panel = self._panel(content, "POWER TRIANGLE")
        triangle_panel.grid(
            row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 0)
        )
        self.power_triangle_canvas = tk.Canvas(
            triangle_panel,
            height=270,
            background=COLORS["surface"],
            highlightthickness=0,
        )
        self.power_triangle_canvas.pack(fill="both", expand=True)
        self._last_power_triangle: ACPowerResult | None = None
        self.power_triangle_canvas.bind(
            "<Configure>", lambda _event: self._draw_power_triangle()
        )

        summary_panel = self._panel(content, "POWER FACTOR & RESULTS")
        summary_panel.grid(
            row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 0)
        )
        self.ac_power_values = ttk.Label(
            summary_panel,
            text="P, Q, S, power factor, and phase angle will appear here.",
            style="Surface.Muted.TLabel",
            justify="left",
            wraplength=390,
        )
        self.ac_power_values.pack(anchor="w")
        self.ac_power_type = ttk.Label(
            summary_panel,
            text="Power factor type: —",
            style="CardTitle.TLabel",
            wraplength=390,
        )
        self.ac_power_type.pack(anchor="w", pady=(13, 0))
        self.ac_power_explanation = ttk.Label(
            summary_panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=390,
            justify="left",
        )
        self.ac_power_explanation.pack(anchor="w", pady=(8, 0))
        self.ac_power_steps = ttk.Label(
            summary_panel,
            text="",
            style="Surface.Muted.TLabel",
            wraplength=390,
            justify="left",
        )
        self.ac_power_steps.pack(anchor="w", pady=(13, 0))

        def calculate_vi() -> None:
            try:
                if input_mode.get() == "Power Factor":
                    result = calculate_ac_power_from_vi_power_factor(
                        voltage.get(),
                        current.get(),
                        angle_value.get(),
                        direction.get(),
                    )
                    name = "AC power (V, I, PF)"
                else:
                    result = calculate_ac_power_from_vi_phase(
                        voltage.get(), current.get(), angle_value.get()
                    )
                    name = "AC power (V, I, φ)"
                self._display_ac_power_result(result, name)
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def calculate_pqs() -> None:
            try:
                mode = pqs_mode.get()
                values = {
                    "P": active.get() if mode in ("P and Q", "P and S", "P, Q and S") else None,
                    "Q": reactive.get() if mode in ("P and Q", "Q and S", "P, Q and S") else None,
                    "S": apparent.get() if mode in ("P and S", "Q and S", "P, Q and S") else None,
                }
                result = calculate_ac_power_from_pqs(
                    values["P"],
                    values["Q"],
                    values["S"],
                    reactive_direction.get(),
                )
                self._display_ac_power_result(result, f"AC power ({mode})")
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear_vi() -> None:
            for variable in (voltage, current, angle_value):
                variable.set("")
            self._clear_ac_power_result()

        def clear_pqs() -> None:
            for variable in (active, reactive, apparent):
                variable.set("")
            self._clear_ac_power_result()

        ttk.Button(
            vi_actions, text="CALCULATE", style="Primary.TButton", command=calculate_vi
        ).pack(side="left")
        ttk.Button(
            vi_actions, text="CLEAR", style="Secondary.TButton", command=clear_vi
        ).pack(side="left", padx=(9, 0))
        ttk.Button(
            pqs_actions, text="SOLVE", style="Primary.TButton", command=calculate_pqs
        ).pack(side="left")
        ttk.Button(
            pqs_actions, text="CLEAR", style="Secondary.TButton", command=clear_pqs
        ).pack(side="left", padx=(9, 0))
        return page

    def _clear_ac_power_result(self) -> None:
        self.ac_power_values.configure(
            text="P, Q, S, power factor, and phase angle will appear here."
        )
        self.ac_power_type.configure(text="Power factor type: —")
        self.ac_power_explanation.configure(text="")
        self.ac_power_steps.configure(text="")
        self._last_power_triangle = None
        self._draw_power_triangle()

    def _display_ac_power_result(self, result: ACPowerResult, name: str) -> None:
        self.ac_power_values.configure(
            text=(
                f"Active power P: {format_number(result.active_power)} W\n"
                f"Reactive power Q: {format_number(result.reactive_power)} VAR\n"
                f"Apparent power S: {format_number(result.apparent_power)} VA\n"
                f"Power factor: {result.power_factor:.4f}\n"
                f"Phase angle φ: {result.phase_angle_degrees:.4f}°"
            )
        )
        self.ac_power_type.configure(text=result.power_factor_type)
        if result.power_factor_type.startswith("Unity"):
            explanation = "Voltage and current are in phase; reactive power is zero."
        elif result.reactive_power > 0:
            explanation = (
                "Inductive load: current lags voltage. Positive Q is plotted above "
                "the active-power axis."
            )
        else:
            explanation = (
                "Capacitive load: current leads voltage. Negative Q is plotted below "
                "the active-power axis."
            )
        self.ac_power_explanation.configure(text=explanation)
        self.ac_power_steps.configure(
            text=f"Formula: {result.formula}\n\nWorking\n" + "\n".join(result.steps)
        )
        self._last_power_triangle = result
        self._draw_power_triangle()
        self._record_result(
            name,
            CalculationResult(
                result.active_power, "W", result.formula, result.steps
            ),
        )

    def _draw_power_triangle(self) -> None:
        canvas = getattr(self, "power_triangle_canvas", None)
        if canvas is None:
            return
        canvas.delete("all")
        width = max(canvas.winfo_width(), 360)
        height = max(canvas.winfo_height(), 230)
        margin = 36
        result = self._last_power_triangle
        if result is None:
            canvas.create_text(
                width / 2,
                height / 2,
                text="Calculate AC power to plot P, Q, and S",
                fill=COLORS["muted"],
                font=("Segoe UI", 10),
            )
            return

        vector_length = min(width - 2 * margin, height - 2 * margin) * 0.76
        active_ratio = result.active_power / result.apparent_power
        reactive_ratio = result.reactive_power / result.apparent_power
        if result.power_factor_type.startswith("Unity"):
            reactive_ratio = 0.0
        origin_x = (width - active_ratio * vector_length) / 2
        origin_y = height / 2 + reactive_ratio * vector_length / 2
        active_x = origin_x + active_ratio * vector_length
        reactive_y = origin_y - reactive_ratio * vector_length
        canvas.create_line(
            margin - 10, origin_y, width - 18, origin_y,
            fill=COLORS["border"], width=1, arrow=tk.LAST,
        )
        canvas.create_line(
            origin_x, height - margin, origin_x, margin,
            fill=COLORS["border"], width=1, arrow=tk.LAST,
        )
        canvas.create_text(
            width - 43, origin_y + 15, text="P (W)", fill=COLORS["muted"]
        )
        canvas.create_text(
            origin_x + 24, margin + 5, text="Q (VAR)", fill=COLORS["muted"]
        )
        canvas.create_line(
            origin_x, origin_y, active_x, reactive_y,
            fill=COLORS["green"], width=3, arrow=tk.LAST,
            tags=("power-apparent",),
        )
        if result.active_power > 0:
            canvas.create_line(
                origin_x, origin_y, active_x, origin_y,
                fill=COLORS["blue"], width=3, arrow=tk.LAST,
                tags=("power-active",),
            )
        if reactive_ratio != 0:
            canvas.create_line(
                active_x, origin_y, active_x, reactive_y,
                fill=COLORS["cyan"], width=3, arrow=tk.LAST,
                tags=("power-reactive",),
            )
        canvas.create_text(
            (origin_x + active_x) / 2,
            origin_y + (15 if result.reactive_power >= 0 else -15),
            text=f"P = {format_number(result.active_power)} W",
            fill=COLORS["blue"],
            font=("Segoe UI Semibold", 9),
            tags=("power-active-label",),
        )
        canvas.create_text(
            active_x + 48,
            (origin_y + reactive_y) / 2 if reactive_ratio else origin_y - 18,
            text=f"Q = {format_number(result.reactive_power)} VAR",
            fill=COLORS["cyan"],
            font=("Segoe UI Semibold", 9),
            tags=("power-reactive-label",),
        )
        canvas.create_text(
            (origin_x + active_x) / 2,
            (origin_y + reactive_y) / 2 - 12,
            text=f"S = {format_number(result.apparent_power)} VA",
            fill=COLORS["green"],
            font=("Segoe UI Semibold", 9),
            tags=("power-apparent-label",),
        )
        angle = math.radians(result.phase_angle_degrees)
        arc_points = []
        for index in range(13):
            point_angle = angle * index / 12
            arc_points.extend(
                (
                    origin_x + 25 * math.cos(point_angle),
                    origin_y - 25 * math.sin(point_angle),
                )
            )
        if len(arc_points) >= 4:
            canvas.create_line(
                *arc_points, fill=COLORS["text"], width=1, smooth=True
            )
        canvas.create_text(
            origin_x + 42,
            origin_y - (30 if result.phase_angle_degrees >= 0 else -30),
            text=f"φ = {result.phase_angle_degrees:.2f}°",
            fill=COLORS["text"],
            font=("Segoe UI", 8),
            tags=("power-angle-label",),
        )
        condition = result.power_factor_type
        canvas.create_text(
            width - 108,
            height - 14,
            text=condition,
            fill=COLORS["muted"],
            font=("Segoe UI", 8),
        )

    def _build_impedance_phasor_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        ttk.Label(
            page,
            text="Combine ideal R, L, and C impedances, then visualize voltage and current phasors.",
            style="Muted.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 14))
        scroll_host = ttk.Frame(page)
        scroll_host.grid(row=1, column=0, sticky="nsew")
        scroll_host.grid_columnconfigure(0, weight=1)
        scroll_host.grid_rowconfigure(0, weight=1)
        page_canvas = tk.Canvas(
            scroll_host, background=COLORS["background"], highlightthickness=0
        )
        page_scrollbar = ttk.Scrollbar(
            scroll_host, orient="vertical", command=page_canvas.yview
        )
        page_canvas.configure(yscrollcommand=page_scrollbar.set)
        page_canvas.grid(row=0, column=0, sticky="nsew")
        page_scrollbar.grid(row=0, column=1, sticky="ns")
        layout = ttk.Frame(page_canvas)
        layout_window = page_canvas.create_window(
            (0, 0), window=layout, anchor="nw"
        )
        layout.bind(
            "<Configure>",
            lambda _event: page_canvas.configure(
                scrollregion=page_canvas.bbox("all")
            ),
        )
        page_canvas.bind(
            "<Configure>",
            lambda event: page_canvas.itemconfigure(
                layout_window, width=event.width
            ),
        )
        layout.grid_columnconfigure((0, 1), weight=1, uniform="impedance_phasor")
        layout.grid_rowconfigure(0, weight=1)

        impedance_panel = self._panel(layout, "SERIES / PARALLEL IMPEDANCE")
        impedance_panel.grid(
            row=0, column=0, sticky="nsew", padx=(0, 8)
        )
        frequency = self._ac_input(impedance_panel, "Frequency (Hz)")[0]
        resistor_values = self._ac_input(
            impedance_panel, "Resistors R (Ω; comma-separated)"
        )[0]
        inductor_values = self._ac_input(
            impedance_panel, "Inductors L (H; comma-separated)"
        )[0]
        capacitor_values = self._ac_input(
            impedance_panel, "Capacitors C (F; comma-separated)"
        )[0]
        ttk.Label(
            impedance_panel,
            text="Leave unused component fields blank. Multiple values are supported.",
            style="Surface.Muted.TLabel",
            wraplength=400,
        ).pack(anchor="w", pady=(0, 8))
        ttk.Label(
            impedance_panel, text="Connection", style="Surface.TLabel"
        ).pack(anchor="w", pady=(0, 4))
        connection = tk.StringVar(value="Series")
        ttk.Combobox(
            impedance_panel,
            textvariable=connection,
            values=("Series", "Parallel"),
            state="readonly",
        ).pack(fill="x")
        impedance_result = ttk.Label(
            impedance_panel,
            text="Impedance results will appear here.",
            style="Surface.Muted.TLabel",
            justify="left",
            wraplength=410,
        )
        impedance_result.pack(anchor="w", pady=(12, 0))
        impedance_steps = ttk.Label(
            impedance_panel,
            text="",
            style="Surface.Muted.TLabel",
            justify="left",
            wraplength=410,
        )
        impedance_steps.pack(anchor="w", pady=(8, 0))

        def calculate_impedance() -> None:
            try:
                components: list[tuple[str, str]] = []
                for kind, variable in (
                    ("R", resistor_values),
                    ("L", inductor_values),
                    ("C", capacitor_values),
                ):
                    raw = variable.get().strip()
                    if not raw:
                        continue
                    parts = raw.split(",")
                    if any(not part.strip() for part in parts):
                        raise ValueError(
                            f"Provide a value for each {kind} component."
                        )
                    components.extend((kind, part.strip()) for part in parts)
                result = calculate_total_impedance(
                    components, frequency.get(), connection.get()
                )
                phase = (
                    "undefined"
                    if result.phase_angle_degrees is None
                    else f"{result.phase_angle_degrees:.4f}°"
                )
                impedance_result.configure(
                    text=(
                        f"Rectangular: {result.rectangular_form}\n"
                        f"Polar: {result.polar_form}\n"
                        f"Magnitude: {format_number(result.magnitude)} Ω\n"
                        f"Phase angle: {phase}"
                    )
                )
                impedance_steps.configure(
                    text=f"Formula: {result.formula}\n\nWorking\n"
                    + "\n".join(result.steps)
                )
                self._record_result(
                    f"{result.connection} impedance",
                    CalculationResult(
                        result.magnitude, "Ω", result.formula, result.steps
                    ),
                )
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear_impedance() -> None:
            for variable in (frequency, resistor_values, inductor_values, capacitor_values):
                variable.set("")
            impedance_result.configure(text="Impedance results will appear here.")
            impedance_steps.configure(text="")

        impedance_actions = ttk.Frame(
            impedance_panel, style="Surface.TFrame"
        )
        impedance_actions.pack(fill="x", pady=(12, 0))
        ttk.Button(
            impedance_actions,
            text="CALCULATE",
            style="Primary.TButton",
            command=calculate_impedance,
        ).pack(side="left")
        ttk.Button(
            impedance_actions,
            text="CLEAR",
            style="Secondary.TButton",
            command=clear_impedance,
        ).pack(side="left", padx=(9, 0))

        phasor_panel = self._panel(layout, "VOLTAGE & CURRENT PHASORS")
        phasor_panel.grid(
            row=0, column=1, sticky="nsew", padx=(8, 0)
        )
        voltage = self._ac_input(phasor_panel, "Voltage (V RMS)")[0]
        current = self._ac_input(phasor_panel, "Current (A RMS)")[0]
        phase = self._ac_input(
            phasor_panel,
            "Voltage-current phase φ (degrees; positive = lagging current)",
        )[0]
        phasor_info = ttk.Label(
            phasor_panel,
            text="Voltage is the 0° reference; current is drawn at -φ.",
            style="Surface.Muted.TLabel",
            wraplength=400,
        )
        phasor_info.pack(anchor="w", pady=(0, 8))
        self.phasor_canvas = tk.Canvas(
            phasor_panel,
            height=270,
            background=COLORS["surface"],
            highlightthickness=0,
        )
        self.phasor_canvas.pack(fill="both", expand=True)
        self._last_phasor_result: PhasorResult | None = None
        self.phasor_canvas.bind(
            "<Configure>", lambda _event: self._draw_phasor_diagram()
        )
        phasor_steps = ttk.Label(
            phasor_panel,
            text="Enter RMS magnitudes and a phase angle to draw phasors.",
            style="Surface.Muted.TLabel",
            justify="left",
            wraplength=400,
        )
        phasor_steps.pack(anchor="w", pady=(8, 0))

        def calculate_phasors() -> None:
            try:
                result = calculate_voltage_current_phasors(
                    voltage.get(), current.get(), phase.get()
                )
                self._last_phasor_result = result
                phasor_info.configure(text=result.relationship)
                phasor_steps.configure(
                    text=f"Formula: {result.formula}\n" + "\n".join(result.steps)
                )
                self._draw_phasor_diagram()
                self._record_result(
                    "Voltage/current phasors",
                    CalculationResult(
                        result.voltage_rms, "V RMS", result.formula, result.steps
                    ),
                )
            except ValueError as error:
                messagebox.showerror("Check your inputs", str(error), parent=self)
            except OSError as error:
                messagebox.showerror(
                    "History could not be saved", str(error), parent=self
                )

        def clear_phasors() -> None:
            for variable in (voltage, current, phase):
                variable.set("")
            self._last_phasor_result = None
            phasor_info.configure(
                text="Voltage is the 0° reference; current is drawn at -φ."
            )
            phasor_steps.configure(
                text="Enter RMS magnitudes and a phase angle to draw phasors."
            )
            self._draw_phasor_diagram()

        phasor_actions = ttk.Frame(phasor_panel, style="Surface.TFrame")
        phasor_actions.pack(fill="x", pady=(10, 0))
        ttk.Button(
            phasor_actions,
            text="DRAW PHASORS",
            style="Primary.TButton",
            command=calculate_phasors,
        ).pack(side="left")
        ttk.Button(
            phasor_actions,
            text="CLEAR",
            style="Secondary.TButton",
            command=clear_phasors,
        ).pack(side="left", padx=(9, 0))
        return page

    def _draw_phasor_diagram(self) -> None:
        canvas = getattr(self, "phasor_canvas", None)
        if canvas is None:
            return
        canvas.delete("all")
        width = max(canvas.winfo_width(), 340)
        height = max(canvas.winfo_height(), 230)
        origin_x = width / 2
        origin_y = height / 2
        margin = 30
        canvas.create_line(
            margin, origin_y, width - margin, origin_y,
            fill=COLORS["border"], width=1, arrow=tk.LAST,
        )
        canvas.create_line(
            origin_x, height - margin, origin_x, margin,
            fill=COLORS["border"], width=1, arrow=tk.LAST,
        )
        canvas.create_text(
            width - margin - 12, origin_y + 14,
            text="Real", fill=COLORS["muted"],
        )
        canvas.create_text(
            origin_x + 22, margin + 4, text="Imaginary", fill=COLORS["muted"]
        )
        result = self._last_phasor_result
        if result is None:
            canvas.create_text(
                origin_x, origin_y - 20,
                text="Enter voltage, current, and phase to view the diagram",
                fill=COLORS["muted"],
                font=("Segoe UI", 9),
            )
            return

        geometry = calculate_visual_phasor_geometry(
            width,
            height,
            result.current_angle_degrees,
        )
        origin_x, origin_y = geometry.origin
        voltage_end = geometry.voltage_end
        current_end = geometry.current_end
        canvas.create_line(
            origin_x, origin_y, *voltage_end,
            fill=COLORS["blue"], width=3, arrow=tk.LAST,
        )
        canvas.create_line(
            origin_x, origin_y, *current_end,
            fill=COLORS["cyan"], width=3, arrow=tk.LAST,
        )
        canvas.create_text(
            voltage_end[0] - 6,
            voltage_end[1] - 18,
            text=f"V = {format_number(result.voltage_rms)} V ∠ 0°",
            fill=COLORS["blue"],
            anchor="center",
            font=("Segoe UI Semibold", 8),
        )
        current_label_y = (
            current_end[1] - 18
            if current_end[1] <= origin_y
            else current_end[1] + 18
        )
        canvas.create_text(
            current_end[0],
            current_label_y,
            text=(
                f"I = {format_number(result.current_rms)} A "
                f"∠ {result.current_angle_degrees:.2f}°"
            ),
            fill=COLORS["cyan"],
            font=("Segoe UI Semibold", 8),
        )
        angle = math.radians(result.current_angle_degrees)
        arc_points = []
        for index in range(13):
            point_angle = angle * index / 12
            arc_points.extend(
                (
                    origin_x + 27 * math.cos(point_angle),
                    origin_y - 27 * math.sin(point_angle),
                )
            )
        canvas.create_line(
            *arc_points, fill=COLORS["text"], width=1, smooth=True
        )
        bisector_angle = math.radians(result.current_angle_degrees / 2)
        canvas.create_text(
            origin_x + 48 * math.cos(bisector_angle),
            origin_y - 48 * math.sin(bisector_angle),
            text=f"φ = {result.phase_angle_degrees:.2f}°",
            fill=COLORS["text"],
            font=("Segoe UI", 8),
        )
        canvas.create_text(
            geometry.legend_position[0],
            geometry.legend_position[1],
            text="Voltage and current vectors are independently scaled for visual clarity.",
            fill=COLORS["muted"],
            anchor="s",
            font=("Segoe UI", 8),
        )

    def _build_formula_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self._page_intro(
            page, "A quick reference for common introductory electrical engineering formulas."
        )
        panel = self._panel(page, "REFERENCE FORMULAS")
        panel.pack(fill="both", expand=True)
        tree = ttk.Treeview(
            panel,
            columns=("formula", "meaning"),
            show="headings",
            selectmode="browse",
        )
        tree.heading("formula", text="FORMULA")
        tree.heading("meaning", text="MEANING & UNITS")
        tree.column("formula", width=250, minwidth=180, stretch=False)
        tree.column("meaning", width=600, minwidth=300, stretch=True)
        for name, formula, meaning in FORMULAS:
            tree.insert("", "end", values=(f"{name}  |  {formula}", meaning))
        tree.pack(fill="both", expand=True)
        return page

    def _build_history_page(self) -> ttk.Frame:
        page = ttk.Frame(self.page_host)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        intro = ttk.Frame(page)
        intro.pack(fill="x")
        ttk.Label(
            intro,
            text="Recent results are stored locally on this computer.",
            style="Muted.TLabel",
        ).pack(side="left", pady=(0, 18))
        self.clear_history_button = ttk.Button(
            intro,
            text="CLEAR HISTORY",
            style="Secondary.TButton",
            command=self._clear_history,
        )
        self.clear_history_button.pack(side="right", pady=(0, 12))
        panel = self._panel(page, "SAVED CALCULATIONS")
        panel.pack(fill="both", expand=True)
        self.history_tree = self._create_history_tree(panel, compact=False)
        self.history_tree.pack(fill="both", expand=True)
        return page

    def _create_history_tree(
        self, parent: tk.Misc, compact: bool
    ) -> ttk.Treeview:
        tree = ttk.Treeview(
            parent,
            columns=("name", "result", "formula", "date"),
            show="headings",
            height=5 if compact else 12,
        )
        headings = {
            "name": "CALCULATION",
            "result": "RESULT",
            "formula": "FORMULA",
            "date": "DATE",
        }
        widths = {"name": 160, "result": 130, "formula": 210, "date": 160}
        for column, heading in headings.items():
            tree.heading(column, text=heading)
            tree.column(
                column,
                width=widths[column],
                minwidth=90,
                stretch=column in ("name", "formula"),
            )
        return tree

    def _record_result(self, name: str, result: CalculationResult) -> None:
        entry = HistoryEntry.create(
            name,
            result.formula,
            f"{format_number(result.value)} {result.unit}",
            result.steps,
        )
        self.history.add(entry)
        self._refresh_history_views()

    def _refresh_history_views(self) -> None:
        for tree in (
            getattr(self, "recent_tree", None),
            getattr(self, "history_tree", None),
        ):
            if tree is None:
                continue
            for item in tree.get_children():
                tree.delete(item)
            for entry in self.history.recent(5 if tree is self.recent_tree else None):
                tree.insert(
                    "",
                    "end",
                    values=(
                        entry.name,
                        entry.result,
                        entry.formula,
                        entry.created_at.replace("T", " ")[:16],
                    ),
                )
        if hasattr(self, "history_metric"):
            self.history_metric.configure(text=f"{len(self.history.entries):02d}")

    def _clear_history(self) -> None:
        if not self.history.entries:
            return
        if not messagebox.askyesno(
            "Clear calculation history",
            "Permanently remove all saved calculations?",
            parent=self,
        ):
            return
        try:
            self.history.clear()
            self._refresh_history_views()
        except OSError as error:
            messagebox.showerror("History could not be cleared", str(error), parent=self)

    def _copy_text(self, text: str) -> None:
        if not text or text.startswith("Your result") or text.startswith("Converted value"):
            messagebox.showinfo("Nothing to copy", "Calculate a result first.", parent=self)
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()

    @staticmethod
    def _clear_entries(
        variables: dict[str, tk.StringVar],
        result: ttk.Label,
        formula: ttk.Label,
        steps: ttk.Label,
    ) -> None:
        for variable in variables.values():
            variable.set("")
        result.configure(text="Your result will appear here")
        formula.configure(text="Formula: —")
        steps.configure(text="")

    @staticmethod
    def _clear_network(
        variable: tk.StringVar,
        result: ttk.Label,
        formula: ttk.Label,
        steps: ttk.Label,
    ) -> None:
        variable.set("")
        result.configure(text="Your result will appear here")
        formula.configure(text="Method: —")
        steps.configure(text="")

    @staticmethod
    def _clear_converter(
        variable: tk.StringVar, result: ttk.Label, formula: ttk.Label
    ) -> None:
        variable.set("")
        result.configure(text="Converted value will appear here")
        formula.configure(text="")
