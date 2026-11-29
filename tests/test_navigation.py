import tempfile
import unittest
from pathlib import Path

from eee_toolkit.ac_power import calculate_ac_power_from_vi_phase
from eee_toolkit.gui import EngineeringToolkit, NAVIGATION_ITEMS
from eee_toolkit.history import HistoryStore
from eee_toolkit.phasors import calculate_voltage_current_phasors


class NavigationTests(unittest.TestCase):
    def test_every_navigation_item_has_a_page(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            history = HistoryStore(Path(temporary_directory) / "history.json")
            app = EngineeringToolkit(history)
            try:
                self.assertEqual(set(app.pages), set(NAVIGATION_ITEMS))
                app.update_idletasks()
                for page_name in NAVIGATION_ITEMS:
                    app.show_page(page_name)
                    self.assertEqual(app.page_title.cget("text"), page_name)

                app.show_page("AC Power Analysis")
                app.update()
                app._last_power_triangle = calculate_ac_power_from_vi_phase(
                    230, 10, -30
                )
                app._draw_power_triangle()
                self.assertGreater(len(app.power_triangle_canvas.find_all()), 10)

                app.show_page("Impedance & Phasors")
                app.update()
                app._last_phasor_result = calculate_voltage_current_phasors(
                    230, 10, 30
                )
                app._draw_phasor_diagram()
                self.assertGreater(len(app.phasor_canvas.find_all()), 5)
                canvas_text = " ".join(
                    str(app.phasor_canvas.itemcget(item, "text"))
                    for item in app.phasor_canvas.find_all()
                    if app.phasor_canvas.type(item) == "text"
                )
                self.assertIn(
                    "Voltage and current vectors are independently scaled",
                    canvas_text,
                )

                power_page = app.pages["AC Power Analysis"]
                app.show_page("AC Power Analysis")
                app.update()
                widgets = list(self._descendants(power_page))
                mode_box = next(
                    widget for widget in widgets
                    if widget.winfo_class() == "TCombobox"
                    and "Power Factor" in str(widget.cget("values"))
                )
                mode_box.current(1)
                mode_box.event_generate("<<ComboboxSelected>>")
                app.update()
                direction_box = next(
                    widget for widget in widgets
                    if widget.winfo_class() == "TCombobox"
                    and "Lagging" in str(widget.cget("values"))
                )
                self.assertEqual(str(direction_box.cget("state")), "readonly")
                entries = [
                    widget for widget in widgets
                    if widget.winfo_class() == "TEntry"
                ]
                for entry, value in zip(entries[:3], ("230", "10", "0.8")):
                    entry.insert(0, value)
                direction_box.current(1)
                calculate_button = next(
                    widget for widget in widgets
                    if widget.winfo_class() == "TButton"
                    and widget.cget("text") == "CALCULATE"
                )
                calculate_button.invoke()
                app.update()
                self.assertIn("Power factor: 0.8000", app.ac_power_values.cget("text"))
                self.assertIn("Leading", app.ac_power_type.cget("text"))
                self.assertLess(app._last_power_triangle.reactive_power, 0)

                for phase, expected_direction in ((30, "above"), (-30, "below")):
                    app._last_power_triangle = calculate_ac_power_from_vi_phase(
                        230, 10, phase
                    )
                    app._draw_power_triangle()
                    active_line = app.power_triangle_canvas.coords(
                        app.power_triangle_canvas.find_withtag("power-active")[0]
                    )
                    self.assertAlmostEqual(
                        (active_line[0] + active_line[2]) / 2,
                        app.power_triangle_canvas.winfo_width() / 2,
                        delta=1,
                    )
                    q_line = app.power_triangle_canvas.find_withtag(
                        "power-reactive"
                    )[0]
                    _x1, y1, _x2, y2 = app.power_triangle_canvas.coords(q_line)
                    if expected_direction == "above":
                        self.assertLess(y2, y1)
                    else:
                        self.assertGreater(y2, y1)

                app._last_power_triangle = calculate_ac_power_from_vi_phase(
                    230, 10, 0
                )
                app._draw_power_triangle()
                self.assertEqual(
                    app.power_triangle_canvas.find_withtag("power-reactive"), ()
                )
                self.assertTrue(
                    app.power_triangle_canvas.find_withtag("power-angle-label")
                )
            finally:
                app.destroy()

    @staticmethod
    def _descendants(widget):
        for child in widget.winfo_children():
            yield child
            yield from NavigationTests._descendants(child)


if __name__ == "__main__":
    unittest.main()
