import math
import unittest

from eee_toolkit.ac_power import (
    calculate_ac_power_from_pqs,
    calculate_ac_power_from_vi_power_factor,
    calculate_ac_power_from_vi_phase,
)


class ACPowerTests(unittest.TestCase):
    def test_voltage_current_phase_calculates_rms_power_quantities(self):
        result = calculate_ac_power_from_vi_phase(230, 10, 60)
        self.assertAlmostEqual(result.active_power, 1150)
        self.assertAlmostEqual(result.reactive_power, 2300 * math.sin(math.radians(60)))
        self.assertAlmostEqual(result.apparent_power, 2300)
        self.assertAlmostEqual(result.power_factor, 0.5)
        self.assertAlmostEqual(result.phase_angle_degrees, 60)
        self.assertIn("Lagging", result.power_factor_type)

    def test_voltage_current_power_factor_mode_calculates_phase_direction(self):
        lagging = calculate_ac_power_from_vi_power_factor(230, 10, 0.8, "Lagging")
        leading = calculate_ac_power_from_vi_power_factor(230, 10, 0.8, "Leading")
        self.assertAlmostEqual(lagging.phase_angle_degrees, math.degrees(math.acos(0.8)))
        self.assertAlmostEqual(leading.phase_angle_degrees, -math.degrees(math.acos(0.8)))
        self.assertAlmostEqual(lagging.active_power, 1840)
        self.assertAlmostEqual(leading.active_power, 1840)
        self.assertAlmostEqual(lagging.power_factor, 0.8)
        self.assertAlmostEqual(leading.power_factor, 0.8)
        self.assertGreater(lagging.reactive_power, 0)
        self.assertLess(leading.reactive_power, 0)

    def test_power_factor_limits_zero_and_unity(self):
        zero_lagging = calculate_ac_power_from_vi_power_factor(120, 2, 0, "Lagging")
        unity = calculate_ac_power_from_vi_power_factor(120, 2, 1, "Leading")
        self.assertEqual(zero_lagging.power_factor, 0)
        self.assertAlmostEqual(zero_lagging.phase_angle_degrees, 90)
        self.assertEqual(unity.power_factor, 1)
        self.assertEqual(unity.phase_angle_degrees, 0)
        self.assertEqual(unity.power_factor_type, "Unity power factor")

    def test_power_factor_mode_rejects_out_of_range_and_invalid_direction(self):
        for value in ("-0.01", "1.01", "nan", "invalid", ""):
            with self.subTest(power_factor=value):
                with self.assertRaises(ValueError):
                    calculate_ac_power_from_vi_power_factor(120, 2, value, "Lagging")
        with self.assertRaisesRegex(ValueError, "Leading or Lagging"):
            calculate_ac_power_from_vi_power_factor(120, 2, 0.8, "unknown")
        with self.assertRaisesRegex(ValueError, "Leading or Lagging"):
            calculate_ac_power_from_vi_power_factor(120, 2, 0.8, None)
        with self.assertRaisesRegex(ValueError, "Voltage"):
            calculate_ac_power_from_vi_power_factor(0, 2, 0.8, "Lagging")
        with self.assertRaisesRegex(ValueError, "Current"):
            calculate_ac_power_from_vi_power_factor(120, 0, 0.8, "Lagging")

    def test_leading_lagging_and_unity_power_factor(self):
        lagging = calculate_ac_power_from_vi_phase(120, 4, 30)
        leading = calculate_ac_power_from_vi_phase(120, 4, -30)
        unity = calculate_ac_power_from_vi_phase(120, 4, 0)
        small_load = calculate_ac_power_from_pqs(
            active_power=0, reactive_power=1e-15
        )
        self.assertIn("Lagging", lagging.power_factor_type)
        self.assertIn("Leading", leading.power_factor_type)
        self.assertEqual(unity.power_factor_type, "Unity power factor")
        self.assertIn("Lagging", small_load.power_factor_type)
        self.assertEqual(small_load.power_factor, 0)
        self.assertLess(leading.reactive_power, 0)
        self.assertGreater(lagging.reactive_power, 0)

    def test_pq_pair_and_power_triangle_relationship(self):
        result = calculate_ac_power_from_pqs(active_power=300, reactive_power=400)
        self.assertAlmostEqual(result.apparent_power, 500)
        self.assertAlmostEqual(result.power_factor, 0.6)
        self.assertAlmostEqual(result.phase_angle_degrees, math.degrees(math.atan2(400, 300)))
        self.assertGreater(result.reactive_power, 0)

    def test_ps_pair_uses_selected_reactive_direction(self):
        inductive = calculate_ac_power_from_pqs(
            active_power=3, apparent_power=5, reactive_direction="Inductive"
        )
        capacitive = calculate_ac_power_from_pqs(
            active_power=3, apparent_power=5, reactive_direction="Capacitive"
        )
        self.assertAlmostEqual(inductive.reactive_power, 4)
        self.assertAlmostEqual(capacitive.reactive_power, -4)
        self.assertIn("Lagging", inductive.power_factor_type)
        self.assertIn("Leading", capacitive.power_factor_type)

    def test_qs_pair_and_consistent_or_inconsistent_pqs(self):
        result = calculate_ac_power_from_pqs(
            reactive_power=-4, apparent_power=5
        )
        self.assertAlmostEqual(result.active_power, 3)
        self.assertIn("Leading", result.power_factor_type)
        consistent = calculate_ac_power_from_pqs(
            active_power=3, reactive_power=4, apparent_power=5
        )
        self.assertAlmostEqual(consistent.power_factor, 0.6)
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            calculate_ac_power_from_pqs(
                active_power=3, reactive_power=4, apparent_power=6
            )

    def test_rejects_physically_invalid_power_combinations(self):
        with self.assertRaisesRegex(ValueError, "at least two"):
            calculate_ac_power_from_pqs(active_power=10)
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            calculate_ac_power_from_pqs(active_power=11, apparent_power=10)
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            calculate_ac_power_from_pqs(reactive_power=-11, apparent_power=10)
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            calculate_ac_power_from_pqs(
                active_power=11, reactive_power=0, apparent_power=10
            )
        with self.assertRaisesRegex(ValueError, "zero or greater"):
            calculate_ac_power_from_pqs(active_power=-1, reactive_power=2)
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            calculate_ac_power_from_pqs(active_power=0, reactive_power=0)

    def test_rejects_invalid_rms_values_and_phase(self):
        with self.assertRaisesRegex(ValueError, "Voltage"):
            calculate_ac_power_from_vi_phase(0, 1, 0)
        with self.assertRaisesRegex(ValueError, "Current"):
            calculate_ac_power_from_vi_phase(1, "bad", 0)
        with self.assertRaisesRegex(ValueError, "Current"):
            calculate_ac_power_from_vi_phase(1, 0, 0)
        with self.assertRaisesRegex(ValueError, "between -90"):
            calculate_ac_power_from_vi_phase(1, 1, 91)
        with self.assertRaisesRegex(ValueError, "finite"):
            calculate_ac_power_from_vi_phase(1, 1, float("nan"))
        with self.assertRaisesRegex(ValueError, "Voltage"):
            calculate_ac_power_from_vi_phase("", 1, 0)
        with self.assertRaisesRegex(ValueError, "Current"):
            calculate_ac_power_from_vi_phase(1, -1, 0)
        with self.assertRaisesRegex(ValueError, "supported numeric range"):
            calculate_ac_power_from_vi_phase("1e308", "1e308", 45)
        with self.assertRaisesRegex(ValueError, "supported numeric range"):
            calculate_ac_power_from_vi_phase("1e-300", "1e-300", 45)


if __name__ == "__main__":
    unittest.main()
