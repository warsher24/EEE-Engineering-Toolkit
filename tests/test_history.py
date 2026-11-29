import tempfile
import unittest
from pathlib import Path

from eee_toolkit.history import HistoryEntry, HistoryStore


class HistoryStoreTests(unittest.TestCase):
    def test_persists_recent_entries_and_clears(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "history.json"
            store = HistoryStore(path, limit=2)
            first = HistoryEntry.create("Ohm's Law", "V = I x R", "20 V", ("step",))
            second = HistoryEntry.create("Power", "P = V x I", "5 W", ("step",))
            third = HistoryEntry.create("Series", "R_total = ΣR", "8 Ω", ("step",))
            store.add(first)
            store.add(second)
            store.add(third)

            reloaded = HistoryStore(path, limit=2)
            self.assertEqual([entry.name for entry in reloaded.recent()], ["Series", "Power"])
            reloaded.clear()
            self.assertEqual(HistoryStore(path).entries, [])

    def test_reports_malformed_history(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "history.json"
            path.write_text("{invalid", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Could not read"):
                HistoryStore(path)


if __name__ == "__main__":
    unittest.main()
