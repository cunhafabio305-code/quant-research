import unittest
from unittest.mock import patch

from agent.run import call_research_tool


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


if __name__ == "__main__":
    unittest.main()
