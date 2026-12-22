import unittest
from datetime import datetime, timedelta

from src.quant_engine import Bar, backtest, sma_crossover_signals


def sample_bars(prices):
    start = datetime(2025, 1, 1)
    return [Bar(start + timedelta(minutes=15*i), p, p+1, p-1, p) for i, p in enumerate(prices)]


class BacktestTests(unittest.TestCase):
    def test_signal_is_lagged_one_bar_and_costs_apply_on_turnover(self):
        bars = sample_bars([10, 11, 12, 13, 14])
        result = backtest(bars, [1, 1, 1, 0, 0], fee_points_per_side=0.5)
        self.assertAlmostEqual(result.gross_points, 3.0)
        self.assertAlmostEqual(result.costs_points, 1.0)
        self.assertAlmostEqual(result.net_points, 2.0)

    def test_short_position_pnl(self):
        bars = sample_bars([10, 9, 8, 7, 6])
        result = backtest(bars, [-1, -1, -1, 0, 0])
        self.assertAlmostEqual(result.gross_points, 3.0)

    def test_invalid_signal_rejected(self):
        with self.assertRaises(ValueError):
            backtest(sample_bars([1, 2, 3]), [0, 2, 0])

    def test_sma_signal_parameters(self):
        bars = sample_bars([1, 2, 3, 4, 5])
        with self.assertRaises(ValueError):
            sma_crossover_signals(bars, fast=5, slow=3)


if __name__ == "__main__":
    unittest.main()
