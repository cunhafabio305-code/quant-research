import tempfile
import unittest
from pathlib import Path

from integrations.profit_csv import load_profit_csv


class ProfitCSVTests(unittest.TestCase):
    def test_imports_nelogica_portuguese_semicolon_export(self):
        content = "Ativo;Data;Hora;Abertura;Máxima;Mínima;Fechamento\nWIN;02/01/2025;09:00;100.000,00;100.200,00;99.900,00;100.150,00\nWIN;02/01/2025;09:15;100.150,00;100.250,00;100.100,00;100.200,00\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profit.csv"
            path.write_text(content, encoding="utf-8")
            bars = load_profit_csv(path)
        self.assertEqual(len(bars), 2)
        self.assertEqual(bars[0].open, 100000.0)
        self.assertEqual(bars[1].timestamp.minute, 15)

    def test_rejects_non_finite_ohlc(self):\n        content = "Timestamp,Open,High,Low,Close\\n2025-01-02 09:00,NaN,101,99,100\\n2025-01-02 09:15,100,101,99,100\\n"\n        with tempfile.TemporaryDirectory() as tmp:\n            path = Path(tmp) / "bad.csv"\n            path.write_text(content, encoding="utf-8")\n            with self.assertRaises(ValueError):\n                load_profit_csv(path)\n\n    def test_rejects_date_without_time(self):
        content = "Data;Abertura;Máxima;Mínima;Fechamento\n02/01/2025;100;101;99;100\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profit.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profit_csv(path)


if __name__ == "__main__":
    unittest.main()
