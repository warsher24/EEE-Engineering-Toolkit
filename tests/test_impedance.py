import math
import unittest

from eee_toolkit.impedance import calculate_total_impedance


class ImpedanceTests(unittest.TestCase):
    def test_series_resistor_and_inductor_rectangular_and_polar_forms(self):
        result = calculate_total_impedance(
            [("R", 10), ("L", 0.1)], 50, "Series"
        )
        expected = complex(10, 2 * math.pi * 50 * 0.1)
        self.assertAlmostEqual(result.impedance.real, expected.real)
        self.assertAlmostEqual(result.impedance.imag, expected.imag)
        self.assertAlmostEqual(result.magnitude, abs(expected))
        self.assertAlmostEqual(result.phase_angle_degrees, math.degrees(math.atan2(expected.imag, expected.real)))
        self.assertIn("+ j", result.rectangular_form)
        self.assertIn("∠", result.polar_form)

    def test_series_capacitor_has_negative_reactance(self):
        result = calculate_total_impedance([("C", 100e-6)], 50, "Series")
        self.assertAlmostEqual(result.impedance.real, 0)
        self.assertAlmostEqual(result.impedance.imag, -1 / (2 * math.pi * 50 * 100e-6))
        self.assertAlmostEqual(result.phase_angle_degrees, -90)

    def test_multiple_series_elements_and_resonant_series_lc(self):
        result = calculate_total_impedance(
            [("R", 4), ("R", 6), ("L", 0.1), ("C", 100e-6)],
            1 / (2 * math.pi * math.sqrt(0.1 * 100e-6)),
            "Series",
        )
        self.assertAlmostEqual(result.impedance.real, 10)
        self.assertAlmostEqual(result.impedance.imag, 0, places=10)
        self.assertAlmostEqual(result.magnitude, 10)

    def test_parallel_resistors(self):
        result = calculate_total_impedance(
            [("R", 10), ("R", 20)], 60, "Parallel"
        )
        self.assertAlmostEqual(result.impedance.real, 20 / 3)
        self.assertAlmostEqual(result.impedance.imag, 0)
        self.assertEqual(result.connection, "Parallel")

    def test_parallel_resistor_and_inductor(self):
        result = calculate_total_impedance(
            [("resistor", 10), ("inductor", 0.1)], 50, "Parallel"
        )
        self.assertGreater(result.impedance.real, 0)
        self.assertGreater(result.impedance.imag, 0)
        self.assertGreater(result.magnitude, 0)

    def test_zero_impedance_has_undefined_polar_phase(self):
        frequency = 1 / (2 * math.pi * math.sqrt(1 * 1))
        result = calculate_total_impedance(
            [("L", 1), ("C", 1)], frequency, "Series"
        )
        self.assertAlmostEqual(result.magnitude, 0, places=12)
        self.assertIsNone(result.phase_angle_degrees)
        self.assertIn("phase undefined", result.polar_form)

    def test_rejects_invalid_connection_frequency_elements_and_values(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            calculate_total_impedance([], 50, "Series")
        with self.assertRaisesRegex(ValueError, "Frequency"):
            calculate_total_impedance([("R", 10)], 0, "Series")
        with self.assertRaisesRegex(ValueError, "Series or Parallel"):
            calculate_total_impedance([("R", 10)], 50, "mixed")
        with self.assertRaisesRegex(ValueError, "type must be R, L, or C"):
            calculate_total_impedance([("X", 10)], 50, "Series")
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_total_impedance([("R", 0)], 50, "Parallel")
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_total_impedance([("L", -1)], 50, "Series")
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_total_impedance([("C", -1)], 50, "Series")
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_total_impedance([("R", 10)], -50, "Series")
        with self.assertRaisesRegex(ValueError, "valid positive number"):
            calculate_total_impedance([("R", "invalid")], 50, "Series")
        with self.assertRaisesRegex(ValueError, "Capacitance"):
            calculate_total_impedance([("C", 1e-308)], 1e308, "Series")
        with self.assertRaisesRegex(ValueError, "supported numeric range"):
            calculate_total_impedance([("R", 1e308), ("R", 1e308)], 50, "Series")


if __name__ == "__main__":
    unittest.main()
