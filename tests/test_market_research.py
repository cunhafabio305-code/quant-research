import tempfile
import unittest
from pathlib import Path

from src.market_research import pearson, scan


class MarketResearchTests(unittest.TestCase):
    def test_pearson_perfect_inverse(self):
        self.assertAlmostEqual(pearson([1, 2, 3], [3, 2, 1]), -1.0)

    def test_scan_aligns_exact_15_minute_intervals(self):
        header = "Timestamp,Open,High,Low,Close\n"
        win = header + "2025.01.02 09:00,100,102,99,101\n2025.01.02 09:15,101,103,100,102\n2025.01.02 10:00,102,104,101,103\n"
        wdo = header + "2025.01.02 09:00,5,5.1,4.9,5.02\n2025.01.02 09:15,5.1,5.2,5.0,5.15\n2025.01.02 10:00,5.15,5.2,5.1,5.16\n"
        with tempfile.TemporaryDirectory() as tmp:
            win_path, wdo_path = Path(tmp) / "win.csv", Path(tmp) / "wdo.csv"
            win_path.write_text(win, encoding="utf-8")
            wdo_path.write_text(wdo, encoding="utf-8")
            result = scan(win_path, wdo_path)
        self.assertEqual(result["cross_market"]["paired_15m_intervals"], 1)
        self.assertEqual(result["WIN"]["bars"], 3)


if __name__ == "__main__":
    unittest.main()
