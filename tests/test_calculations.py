import unittest

from eee_toolkit.calculations import (
    calculate_electrical_power,
    calculate_ohms_law,
    calculate_resistance_network,
)


class OhmsLawTests(unittest.TestCase):
    def test_voltage_current_times_resistance(self):
        result = calculate_ohms_law(
            "Voltage", {"Voltage": "", "Current": "2", "Resistance": "10"}
        )
        self.assertEqual(result.value, 20)
        self.assertEqual(result.unit, "V")
        self.assertEqual(result.formula, "V = I x R")

    def test_current_and_resistance(self):
        current = calculate_ohms_law(
            "Current", {"Voltage": "12", "Current": "", "Resistance": "4"}
        )
        resistance = calculate_ohms_law(
            "Resistance", {"Voltage": "12", "Current": "3", "Resistance": ""}
        )
        self.assertEqual(current.value, 3)
        self.assertEqual(resistance.value, 4)

    def test_requires_exactly_two_known_values(self):
        with self.assertRaisesRegex(ValueError, "exactly two"):
            calculate_ohms_law(
                "Voltage",
                {"Voltage": "", "Current": "2", "Resistance": ""},
            )
        with self.assertRaisesRegex(ValueError, "exactly two"):
            calculate_ohms_law(
                "Voltage",
                {"Voltage": "", "Current": "2", "Resistance": "3", "extra": "4"},
            )

    def test_rejects_zero_negative_nonfinite_and_non_numeric_values(self):
        for invalid in ("0", "-1", "nan", "inf", "not a number"):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    calculate_ohms_law(
                        "Voltage",
                        {"Voltage": "", "Current": invalid, "Resistance": "3"},
                    )


class PowerTests(unittest.TestCase):
    def test_power_voltage_and_current(self):
        power = calculate_electrical_power(
            "Power", {"Power": "", "Voltage": "12", "Current": "2"}
        )
        voltage = calculate_electrical_power(
            "Voltage", {"Power": "24", "Voltage": "", "Current": "2"}
        )
        current = calculate_electrical_power(
            "Current", {"Power": "24", "Voltage": "12", "Current": ""}
        )
        self.assertEqual((power.value, voltage.value, current.value), (24, 12, 2))

    def test_rejects_zero_denominator(self):
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_electrical_power(
                "Current", {"Power": "24", "Voltage": "0", "Current": ""}
            )

    def test_rejects_overflowing_result(self):
        with self.assertRaisesRegex(ValueError, "numeric range"):
            calculate_electrical_power(
                "Power",
                {"Power": "", "Voltage": "1e308", "Current": "1e308"},
            )


class ResistanceNetworkTests(unittest.TestCase):
    def test_series_network_matches_prototype(self):
        result = calculate_resistance_network(["10", "20", "30"], "Series")
        self.assertEqual(result.value, 60)
        self.assertEqual(result.unit, "Ω")

    def test_parallel_network_matches_prototype(self):
        result = calculate_resistance_network(["6", "3"], "Parallel")
        self.assertAlmostEqual(result.value, 2)

    def test_one_resistor_and_empty_values(self):
        self.assertEqual(
            calculate_resistance_network(["4"], "Series").value,
            calculate_resistance_network(["4"], "Parallel").value,
        )
        with self.assertRaisesRegex(ValueError, "at least one"):
            calculate_resistance_network(["", " "], "Series")
        with self.assertRaisesRegex(ValueError, "each resistor"):
            calculate_resistance_network(["10", "", "20"], "Parallel")

    def test_rejects_invalid_resistances_and_modes(self):
        for invalid in ("0", "-2", "nan", "oops"):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    calculate_resistance_network([invalid], "Series")
        with self.assertRaisesRegex(ValueError, "Series or Parallel"):
            calculate_resistance_network(["10"], "unknown")


if __name__ == "__main__":
    unittest.main()
