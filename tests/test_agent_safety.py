import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent.run import call_research_tool
from src.quant_engine import Bar
from datetime import datetime, timedelta


class AgentToolSafetyTests(unittest.TestCase):
    def test_unknown_tool_is_rejected(self):
        result = call_research_tool("place_order", {})
        self.assertFalse(result["ok"])
        self.assertIn("não autorizada", result["error"])

    def test_invalid_sma_periods_are_rejected(self):
        result = call_research_tool("diagnostic_backtest", {
            "symbol": "WIN", "fast_period": 30, "slow_period": 10,
            "fee_points_per_side": 0, "slippage_points_per_side": 0,
        })
        self.assertFalse(result["ok"])

    def test_profit_reader_requires_configured_csv(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                call_research_tool("read_platform_market_data", {
                    "platform": "PROFIT_CSV", "symbol": "WIN", "timeframe": "M15", "count": 10
                })

    def test_paper_simulation_reports_zero_real_orders(self):
        bars = [Bar(datetime(2025, 1, 1) + timedelta(minutes=15*i), p, p+1, p-1, p)
                for i, p in enumerate(range(100, 140))]
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "win.csv"
            csv_path.write_text(
                "Timestamp,Open,High,Low,Close\n" +
                "".join(f"2025-01-01 {9+i//4:02d}:{(i%4)*15:02d},{p},{p+1},{p-1},{p}\n"
                        for i, p in enumerate(range(100, 140))),
                encoding="utf-8"
            )
            with patch.dict(os.environ, {"PROFIT_CSV_WIN": str(csv_path)}):
                result = call_research_tool("paper_simulate_platform_data", {
                    "platform": "PROFIT_CSV", "symbol": "WIN", "timeframe": "M15",
                    "count": 40, "fast_period": 2, "slow_period": 5,
                    "fee_points_per_side": 0, "slippage_points_per_side": 0
                })
        self.assertEqual(result["mode"], "PAPER_ONLY")
        self.assertEqual(result["real_orders_sent"], 0)


if __name__ == "__main__":
    unittest.main()
