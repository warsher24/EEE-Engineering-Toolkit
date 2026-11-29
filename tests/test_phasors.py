import math
import unittest

from eee_toolkit.phasors import calculate_voltage_current_phasors
from eee_toolkit.phasors import calculate_visual_phasor_geometry


class PhasorTests(unittest.TestCase):
    def test_visual_geometry_independently_normalizes_both_arrows(self):
        lagging = calculate_visual_phasor_geometry(800, 500, -30)
        leading = calculate_visual_phasor_geometry(800, 500, 45)
        small = calculate_visual_phasor_geometry(340, 230, -30)
        self.assertAlmostEqual(lagging.voltage_length, lagging.current_length)
        self.assertGreater(lagging.voltage_length, 0)
        self.assertAlmostEqual(
            lagging.voltage_end,
            (lagging.origin[0] + lagging.voltage_length, lagging.origin[1]),
        )
        self.assertGreater(lagging.current_end[1], lagging.origin[1])
        self.assertGreater(leading.origin[1], leading.current_end[1])
        self.assertGreater(small.voltage_length, 0)
        self.assertGreater(small.current_length, 0)

    def test_lagging_current_phasors(self):
        result = calculate_voltage_current_phasors(120, 5, 30)
        self.assertEqual(result.voltage_phasor, complex(120, 0))
        self.assertAlmostEqual(result.current_phasor.real, 5 * math.cos(math.radians(30)))
        self.assertAlmostEqual(result.current_phasor.imag, -2.5)
        self.assertEqual(result.current_angle_degrees, -30)
        self.assertEqual(result.relationship, "Lagging current (inductive)")

    def test_leading_and_in_phase_phasors(self):
        leading = calculate_voltage_current_phasors(120, 5, -45)
        unity = calculate_voltage_current_phasors(120, 5, 0)
        self.assertEqual(leading.current_angle_degrees, 45)
        self.assertEqual(leading.relationship, "Leading current (capacitive)")
        self.assertEqual(unity.current_phasor.imag, 0)
        self.assertEqual(unity.relationship, "In phase (unity power factor)")

    def test_rejects_invalid_magnitudes_and_phase(self):
        with self.assertRaisesRegex(ValueError, "Voltage"):
            calculate_voltage_current_phasors(0, 1, 0)
        with self.assertRaisesRegex(ValueError, "Current"):
            calculate_voltage_current_phasors(1, -1, 0)
        with self.assertRaisesRegex(ValueError, "between -180"):
            calculate_voltage_current_phasors(1, 1, 181)
        with self.assertRaisesRegex(ValueError, "valid number"):
            calculate_voltage_current_phasors(1, 1, "invalid")


if __name__ == "__main__":
    unittest.main()
