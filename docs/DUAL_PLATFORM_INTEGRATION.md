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
MT5_SYMBOL_WIN=YOUR_EXACT_WIN_SYMBOL
MT5_SYMBOL_WDO=YOUR_EXACT_WDO_SYMBOL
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

## Validation before enabling local use

1. Confirm the exact WIN/WDO symbols in MT5 Market Watch.
2. Export one small M15 CSV from Profit and validate the parsed timestamp and price scale.
3. Confirm both platforms' timestamps/timezones against a known market event; do not assume either is Brasília time.
4. Compare overlapping bars, prices, session boundaries and contract symbols.
5. Run paper simulation only after the data source has passed validation.

Never commit broker passwords, API keys, account identifiers, or exported account information.
