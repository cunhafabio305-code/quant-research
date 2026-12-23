# Dual platform integration: MT5 + Profit

## Scope

Both adapters are read-only. The simulator is local and never sends orders. No account, balance, positions, order history, or broker execution API is accessed.

## Confirmed MT5 contract names

The user confirmed these exact Market Watch names:
- WIN: `wing27`
- WDO: `wdof27`

They are prefilled in `.env.example`. Verify that both are visible and selected in the actual broker terminal. These are dated contracts, not continuous symbols; contract rollover must be handled deliberately.

Install the MT5 Python bridge on Windows:

```powershell
pip install -r requirements-mt5.txt
```

The adapter reads completed bars only (bar index 1 onward) for M1/M5/M15. MT5 epoch timestamps are UTC, stored internally as naive UTC clock values. It does not call order, account, position, or login methods. See [MetaTrader 5 Python integration](https://www.mql5.com/en/docs/python_metatrader5) and [copy_rates_from_pos](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrompos_py).

## Profit CSV configuration

The currently supported Profit path is manual historical CSV export, not a live feed. Export separate M15 files for the exact contracts, and configure the real local paths in `.env`:

```text
PROFIT_CSV_WIN=C:/QuantFenix/inbox/WING27_M15.csv
PROFIT_CSV_WDO=C:/QuantFenix/inbox/WDOF27_M15.csv
PROFIT_SYMBOL_WIN=wing27
PROFIT_SYMBOL_WDO=wdof27
PROFIT_TIMEFRAME=M15
```

The paths above are examples. Create the folder, export the files from Profit, and replace the paths if your files are stored elsewhere. Do not upload private account data or commit exported CSVs. If the CSV has an Ativo/Ticker column, the importer filters rows against the configured contract; it accepts Portuguese OHLC headers and Brazilian decimal notation. Date-only rows are rejected.

See [Nelogica historical data export](https://ajuda.nelogica.com.br/hc/pt-br/articles/360044287672-Como-exportar-dados-hist%C3%B3ricos-de-ativos-para-o-Excel).

## Real-time Profit is not enabled

RTD/DDE requires a separate Windows Excel bridge. ProfitDLL requires the applicable Nelogica license and SDK/manual. We will not guess DLL signatures or claim live integration without the licensed SDK. References: [RTD/DDE setup](https://ajuda.nelogica.com.br/hc/pt-br/articles/360044293432-Como-configurar-RTD-DDE-no-Profit) and [ProfitDLL access](https://ajuda.nelogica.com.br/hc/pt-br/articles/51583791325211-Como-obter-acesso-%C3%A0-ProfitDLL).

## Paper simulation assumptions

A signal calculated at bar close is applied at the next bar open. Costs and slippage are charged on entry and exit. The simulator reports trade-level points, win rate, profit factor, expectancy, and sampled mark-to-market drawdown. It has no intrabar path, stop/target ordering, queue priority, partial fills, latency, or market-impact model. It is not tick-accurate and is not a live PnL estimate.

## Local setup and validation

1. Install base dependencies: `pip install -r requirements.txt`.
2. Install MT5 bridge on Windows: `pip install -r requirements-mt5.txt`.
3. Copy `.env.example` to `.env`.
4. Keep `MT5_SYMBOL_WIN=wing27` and `MT5_SYMBOL_WDO=wdof27`; verify these names in Market Watch.
5. Replace the two Profit CSV example paths with the actual exported file paths.
6. Run unit tests: `python -m unittest discover -s tests -v`.
7. Run source smoke tests: `python -m scripts.check_platforms --timeframe M15 --count 100`. It reads 100 completed MT5 bars and imports the configured Profit CSVs; no orders are sent.
8. Check the last timestamps, OHLC scale, contract identity, missing bars, session boundaries, and timezone before paper simulation.
9. After source validation, run `streamlit run app.py` and request a paper simulation.

Profit CSV timestamps are treated as naive local clock values until their timezone is verified. Do not directly compare them with MT5 UTC timestamps before explicit normalization.

Never commit broker passwords, API keys, account identifiers, or exported account information.
