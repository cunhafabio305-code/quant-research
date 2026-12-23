import unittest
from datetime import datetime, timedelta

from src.quant_engine import Bar
from src.paper_trading import simulate_next_open


class PaperSimulationTests(unittest.TestCase):
    def test_paper_simulation_charges_round_trip_costs(self):
        start = datetime(2025, 1, 1)
        bars = [Bar(start + timedelta(minutes=15*i), p, p+1, p-1, p) for i, p in enumerate([10, 11, 12, 13, 14])]
        result = simulate_next_open(bars, [1, 1, 1, 0, 0], fee_points_per_side=0.5)
        self.assertEqual(result["mode"], "PAPER_ONLY")
        self.assertEqual(result["real_orders_sent"], 0)
        self.assertAlmostEqual(result["net_points"], 2.0)
        self.assertEqual(result["trade_count"], 1)

    def test_invalid_signals_rejected(self):
        bars = [Bar(datetime(2025,1,1)+timedelta(minutes=15*i), p, p+1, p-1, p) for i,p in enumerate([1,2,3])]
        with self.assertRaises(ValueError):
            simulate_next_open(bars, [0, 2, 0])


if __name__ == "__main__":
    unittest.main()
