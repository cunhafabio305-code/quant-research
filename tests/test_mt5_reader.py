import unittest
from unittest.mock import patch

from integrations.mt5_reader import _symbol_for


class MT5ReaderTests(unittest.TestCase):
    def test_symbol_mapping_is_explicit(self):
        with patch.dict("os.environ", {"MT5_SYMBOL_WIN": "WINJ27"}):
            self.assertEqual(_symbol_for("WIN"), "WINJ27")

    def test_missing_symbol_mapping_fails_closed(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                _symbol_for("WDO")


if __name__ == "__main__":
    unittest.main()
