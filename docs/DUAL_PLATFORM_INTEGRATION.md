# Dual platform integration: MT5 + Profit

## Scope of this milestone

Both platform adapters are read-only. The paper simulator is deterministic and local; it never sends an order. No account login, account balance, positions, order history, or broker execution APIs are called.

## MetaTrader 5

Install on Windows in the same environment as the running MT5 terminal:

```powershell
pip install -r requirements-mt5.txt
```

Set the exact symbols visible in Market Watch in local `.env`:

```text
MT5_SYMBOL_WIN=wing27
MT5_SYMBOL_WDO=wdof27
# Optional:
MT5_TERMINAL_PATH=C:\\Program Files\\Your MT5 Broker\\terminal64.exe
```

The adapter retrieves completed bars only (bar index 1 onward) for M1, M5 or M15. It converts MT5 epoch timestamps to UTC clock values (stored as naive datetimes internally); the user must explicitly convert to the broker/session timezone before comparing with Profit exports. It does not call `order_send`, `login`, account, positions, or order functions. MT5's Python integration communicates with the installed terminal and only returns history available in the chart. See the official [Python integration reference](https://www.mql5.com/en/docs/python_metatrader5) and [copy_rates_from_pos](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrompos_py).

## Profit / Nelogica

### Current supported path: historical CSV export

In Profit, use the platform menu for historical data export, select WIN/WDO and the required timeframe, then save CSV files outside source control. Configure:

```text
PROFIT_CSV_WIN=C:\\QuantFenix\\inbox\\WIN_M15.csv
PROFIT_CSV_WDO=C:\\QuantFenix\\inbox\\WDO_M15.csv
```

The importer accepts Portuguese headers such as Data, Hora, Abertura, Máxima, Mínima and Fechamento, with semicolon/comma decimal formats. It rejects date-only rows because the intraday time cannot safely be inferred. Historical export limits depend on the Profit version and chart history. See [Nelogica historical export instructions](https://ajuda.nelogica.com.br/hc/pt-br/articles/360044287672-Como-exportar-dados-hist%C3%B3ricos-de-ativos-para-o-Excel).

### Real-time path: not enabled in this milestone

Nelogica documents RTD/DDE export through Excel. That route needs a Windows Excel bridge and only one RTD/DDE export at a time according to its support article. A direct native feed is available through ProfitDLL, which requires a separate Nelogica license and the SDK/manual from the user's account. We will not guess DLL signatures or claim a direct API integration without that licensed SDK. See [RTD/DDE setup](https://ajuda.nelogica.com.br/hc/pt-br/articles/360044293432-Como-configurar-RTD-DDE-no-Profit) and [ProfitDLL access](https://ajuda.nelogica.com.br/hc/pt-br/articles/51583791325211-Como-obter-acesso-%C3%A0-ProfitDLL).

## Paper simulation

The simulator applies a signal formed at bar close at the next bar open, charges round-trip fees and slippage, and reports trade-level PnL. Its maximum drawdown is calculated from the sampled open-marked equity curve and final liquidation; it does not include intrabar adverse excursions. It is not tick-accurate and has no queue, latency, partial-fill or market-impact model. A paper result must never be interpreted as a live fill or live PnL.

## User-confirmed contract mapping

The user supplied these exact MT5 Market Watch names:
- WIN -> `wing27`
- WDO -> `wdof27`

These values are written into the example environment template. They must still be verified in the user's actual terminal because broker symbol suffixes and available expiries can differ. The Profit CSV paths in `.env.example` are examples only; create the directory, export the files, and replace the paths with the real local file locations. Export separate M15 files for each contract. If the export includes an Ativo/Ticker column, the importer filters it against the configured expected symbol.

## Repeatable local validation

1. Install base dependencies: `pip install -r requirements.txt`.
2. On Windows with MT5 installed, install the terminal bridge: `pip install -r requirements-mt5.txt`.
3. Copy `.env.example` to `.env`, then set the real Profit CSV paths and OpenAI API configuration locally. Never commit `.env` or exported CSVs.
4. Run unit tests: `python -m unittest discover -s tests -v`.
5. Run the platform smoke test: `python -m scripts.check_platforms --timeframe M15 --count 100`. It reads 100 completed MT5 bars and imports the configured Profit CSVs; it never sends orders.
6. Confirm exact contracts, timeframe, timestamp basis, OHLC scale and session alignment before any paper simulation.
7. Only after the smoke test passes, start the UI with `streamlit run app.py` and request a paper simulation.

MT5 epoch values are UTC. Profit CSV timestamps are naive local clock values until the export's timezone is confirmed. Do not directly compare the two timestamp series before normalization.

Never commit broker passwords, API keys, account identifiers, or exported account information.
