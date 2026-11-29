import unittest

from eee_toolkit.units import convert_units


class UnitConversionTests(unittest.TestCase):
    def test_converts_all_supported_dimensions(self):
        self.assertEqual(convert_units(1, "V", "mV"), 1000)
        self.assertEqual(convert_units(1000, "mA", "A"), 1)
        self.assertEqual(convert_units(1, "MΩ", "kΩ"), 1000)
        self.assertEqual(convert_units(1, "kW", "W"), 1000)
        self.assertEqual(convert_units(1, "A", "µA"), 1_000_000)

    def test_same_unit_and_signed_values(self):
        self.assertEqual(convert_units(-2.5, "V", "V"), -2.5)

    def test_rejects_incompatible_units_and_invalid_numbers(self):
        with self.assertRaisesRegex(ValueError, "same measurement type"):
            convert_units(1, "V", "A")
        for invalid in ("nan", "inf", "not a number"):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    convert_units(invalid, "V", "mV")
        with self.assertRaisesRegex(ValueError, "numeric range"):
            convert_units("1e308", "kW", "mW")


if __name__ == "__main__":
    unittest.main()
