import math
import unittest

from eee_toolkit.ac_analysis import (
    REACTANCE_TOLERANCE_OHMS,
    calculate_capacitive_reactance,
    calculate_inductive_reactance,
    calculate_resonant_frequency,
    calculate_series_rlc,
    format_net_reactance,
    format_phase_angle,
    format_power_factor,
)


class ReactanceTests(unittest.TestCase):
    def test_inductive_reactance_in_henries_and_millihenries(self):
        henries = calculate_inductive_reactance(50, 0.1)
        millihenries = calculate_inductive_reactance(1000, 20, "mH")
        self.assertAlmostEqual(henries.value, 10 * math.pi)
        self.assertAlmostEqual(millihenries.value, 40 * math.pi)
        self.assertEqual(henries.unit, "Ω")

    def test_capacitive_reactance_in_farads_and_microfarads(self):
        farads = calculate_capacitive_reactance(50, 100e-6)
        microfarads = calculate_capacitive_reactance(50, 100, "µF")
        self.assertAlmostEqual(farads.value, 1 / (2 * math.pi * 50 * 100e-6))
        self.assertAlmostEqual(farads.value, microfarads.value)

    def test_reactance_rejects_zero_and_invalid_inputs(self):
        with self.assertRaisesRegex(ValueError, "Frequency"):
            calculate_inductive_reactance(0, 0.1)
        with self.assertRaisesRegex(ValueError, "Capacitance"):
            calculate_capacitive_reactance(50, 0)
        with self.assertRaisesRegex(ValueError, "unit"):
            calculate_inductive_reactance(50, 10, "µH")

    def test_capacitive_reactance_rejects_underflowing_denominator(self):
        with self.assertRaisesRegex(ValueError, "denominator"):
            calculate_capacitive_reactance("1e-300", "1e-300")

    def test_reactance_rejects_negative_empty_and_extreme_values(self):
        for args in (
            (-50, 0.1),
            (50, -0.1),
            ("", 0.1),
            ("1e308", "1e308"),
        ):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    calculate_inductive_reactance(*args)
        for args in (
            (-50, 100e-6),
            (50, -100e-6),
            ("", 100e-6),
            ("1e308", "1e308"),
        ):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    calculate_capacitive_reactance(*args)


class SeriesRLCTests(unittest.TestCase):
    def test_inductive_and_capacitive_series_circuits(self):
        inductive = calculate_series_rlc(10, 0.1, 100e-6, 100)
        capacitive = calculate_series_rlc(10, 0.1, 100e-6, 10)
        self.assertEqual(inductive.circuit_type, "Inductive")
        self.assertGreater(inductive.net_reactance, 0)
        self.assertEqual(capacitive.circuit_type, "Capacitive")
        self.assertLess(capacitive.net_reactance, 0)
        self.assertGreater(inductive.impedance, 10)
        self.assertLessEqual(inductive.power_factor, 1)

    def test_series_circuit_at_resonance(self):
        inductance = 0.1
        capacitance = 100e-6
        frequency = calculate_resonant_frequency(inductance, capacitance).value
        result = calculate_series_rlc(10, inductance, capacitance, frequency)
        self.assertEqual(result.circuit_type, "At resonance")
        self.assertEqual(
            result.net_reactance,
            result.inductive_reactance - result.capacitive_reactance,
        )
        self.assertLessEqual(abs(result.net_reactance), REACTANCE_TOLERANCE_OHMS)
        self.assertAlmostEqual(result.inductive_reactance, result.capacitive_reactance)
        self.assertAlmostEqual(result.impedance, 10)
        self.assertAlmostEqual(result.phase_angle_degrees, 0)
        self.assertAlmostEqual(result.power_factor, 1)

    def test_slight_positive_and_negative_errors_are_within_resonance_tolerance(self):
        inductance = 0.1
        capacitance = 100e-6
        resonance = calculate_resonant_frequency(inductance, capacitance).value
        slightly_inductive = calculate_series_rlc(
            10, inductance, capacitance, resonance + 1e-5
        )
        slightly_capacitive = calculate_series_rlc(
            10, inductance, capacitance, resonance - 1e-5
        )
        self.assertGreater(slightly_inductive.net_reactance, 0)
        self.assertLess(slightly_capacitive.net_reactance, 0)
        self.assertLessEqual(
            abs(slightly_inductive.net_reactance), REACTANCE_TOLERANCE_OHMS
        )
        self.assertLessEqual(
            abs(slightly_capacitive.net_reactance), REACTANCE_TOLERANCE_OHMS
        )
        self.assertEqual(slightly_inductive.circuit_type, "At resonance")
        self.assertEqual(slightly_capacitive.circuit_type, "At resonance")

    def test_circuits_outside_tolerance_keep_their_reactive_classification(self):
        inductance = 0.1
        capacitance = 100e-6
        resonance = calculate_resonant_frequency(inductance, capacitance).value
        inductive = calculate_series_rlc(
            10, inductance, capacitance, resonance + 1e-3
        )
        capacitive = calculate_series_rlc(
            10, inductance, capacitance, resonance - 1e-3
        )
        self.assertGreater(inductive.net_reactance, REACTANCE_TOLERANCE_OHMS)
        self.assertLess(
            capacitive.net_reactance, -REACTANCE_TOLERANCE_OHMS
        )
        self.assertEqual(inductive.circuit_type, "Inductive")
        self.assertEqual(capacitive.circuit_type, "Capacitive")

    def test_resonance_display_suppresses_signed_zero_noise(self):
        self.assertEqual(format_net_reactance(-1.52109e-5), "≈ 0.0000 Ω")
        self.assertEqual(format_phase_angle(-0.000087), "0.0000°")
        self.assertEqual(format_power_factor(0.999999999), "1.0000")
        self.assertEqual(format_net_reactance(-0.01), "-0.01 Ω")

    def test_series_rlc_rejects_zero_denominators_and_invalid_values(self):
        with self.assertRaisesRegex(ValueError, "Resistance"):
            calculate_series_rlc(0, 0.1, 100e-6, 50)
        with self.assertRaisesRegex(ValueError, "Frequency"):
            calculate_series_rlc(10, 0.1, 100e-6, 0)
        with self.assertRaisesRegex(ValueError, "Inductance"):
            calculate_series_rlc(10, "invalid", 100e-6, 50)
        for args in (
            (-10, 0.1, 100e-6, 50),
            (10, -0.1, 100e-6, 50),
            (10, 0.1, -100e-6, 50),
            (10, 0.1, 100e-6, -50),
            ("", 0.1, 100e-6, 50),
            (10, 1e308, 1e308, 50),
        ):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    calculate_series_rlc(*args)


class ResonanceTests(unittest.TestCase):
    def test_resonant_frequency_with_si_prefix_inputs(self):
        result = calculate_resonant_frequency(100, 10, "mH", "µF")
        self.assertAlmostEqual(
            result.value, 1 / (2 * math.pi * math.sqrt(0.1 * 10e-6))
        )
        self.assertEqual(result.unit, "Hz")

    def test_resonance_rejects_zero_and_invalid_values(self):
        with self.assertRaisesRegex(ValueError, "Inductance"):
            calculate_resonant_frequency(0, 10e-6)
        with self.assertRaisesRegex(ValueError, "Capacitance"):
            calculate_resonant_frequency(0.1, 0)
        with self.assertRaisesRegex(ValueError, "unit"):
            calculate_resonant_frequency(0.1, 10, "H", "nF")
        for args in ((-0.1, 10e-6), (0.1, -10e-6), ("", 10e-6), (1e-300, 1e-300)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    calculate_resonant_frequency(*args)


if __name__ == "__main__":
    unittest.main()
