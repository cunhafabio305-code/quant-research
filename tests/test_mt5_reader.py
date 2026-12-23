import os
import unittest
from unittest.mock import patch

from integrations.mt5_reader import _symbol_for


class MT5ReaderTests(unittest.TestCase):
    def test_confirmed_user_symbols_are_mapped_exactly(self):
        with patch.dict(os.environ, {
            "MT5_SYMBOL_WIN": "wing27",
            "MT5_SYMBOL_WDO": "wdof27",
        }):
            self.assertEqual(_symbol_for("WIN"), "wing27")
            self.assertEqual(_symbol_for("WDO"), "wdof27")

    def test_missing_symbol_mapping_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                _symbol_for("WDO")

    def test_unknown_logical_symbol_is_rejected(self):
        with self.assertRaises(ValueError):
            _symbol_for("PETR4")


if __name__ == "__main__":
    unittest.main()
