import csv
import tempfile
import unittest
from pathlib import Path

from scripts.validate_data import audit_csv


class AuditCsvTests(unittest.TestCase):
    def write_csv(self, rows):
        tmp = tempfile.NamedTemporaryFile(mode="w", newline="", suffix=".csv", delete=False, encoding="utf-8")
        writer = csv.DictWriter(tmp, fieldnames=["Timestamp", "Open", "High", "Low", "Close", "TickVolume"])
        writer.writeheader()
        writer.writerows(rows)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink, missing_ok=True)
        return tmp.name

    def test_valid_ohlc(self):
        path = self.write_csv([{"Timestamp":"2025-01-02 10:00:00","Open":"10","High":"12","Low":"9","Close":"11","TickVolume":"5"}])
        self.assertTrue(audit_csv(path)["ok"])

    def test_duplicate_timestamp_is_flagged(self):
        row = {"Timestamp":"2025-01-02 10:00:00","Open":"10","High":"12","Low":"9","Close":"11","TickVolume":"5"}
        self.assertFalse(audit_csv(self.write_csv([row, row]))["ok"])

    def test_invalid_ohlc_is_flagged(self):
        row = {"Timestamp":"2025-01-02 10:00:00","Open":"10","High":"8","Low":"9","Close":"11","TickVolume":"5"}
        self.assertFalse(audit_csv(self.write_csv([row]))["ok"])


if __name__ == "__main__":
    unittest.main()
