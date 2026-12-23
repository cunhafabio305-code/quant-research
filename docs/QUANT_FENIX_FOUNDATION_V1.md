# Quant Fenix Lab — Foundation v1

## What changed in this branch

- Adds `mql5/RobotDataCollector_v2.mq5`, an append-mode OHLC collector.
- Adds a standard-library CSV quality auditor and unit tests.
- Keeps timestamps in broker/server time and records that basis explicitly.
- Removes candle-colour-derived fields named MAE/MFE. Candle excursions are not trade MAE/MFE.
- Flushes each bar by default and checks file-write failures.

## Important limitations

1. This collector records the last completed bar when a new tick arrives. If no subsequent tick arrives, the final bar may not be written. Use an `OnTimer`-based finalization design if that edge case must be covered.
2. Append mode prevents startup truncation, but the collector does not yet perform restart-safe timestamp deduplication. Run the auditor and deduplicate only in a derived dataset; preserve raw files unchanged.
3. The timestamp is the broker's server clock. Do not infer Brasília time or US daylight-saving status from it. Establish the broker timezone/offset from broker documentation and convert using an explicit IANA timezone in Python.
4. MT5 OHLC bars cannot reveal intrabar event order. Do not claim a target was reached before a stop from OHLC alone.
5. `TickVolume` is tick count, not necessarily traded contract volume.

## Run quality checks

```bash
python -m unittest discover -s tests -v
python scripts/validate_data.py data/WIN_M15_Data_Full.csv --timezone America/Sao_Paulo
python scripts/validate_data.py data/WDO_M15_Data_Full.csv --timezone America/Sao_Paulo
```

Only pass `America/Sao_Paulo` if the CSV timestamps are actually in that timezone. Otherwise use the broker's documented IANA timezone or omit the argument.

## Research acceptance gates

No strategy is promoted based on cumulative profit alone. Require chronological train/validation/test splits, walk-forward evaluation, realistic spread/commission/slippage, a documented fill model, multiple-testing control, confidence intervals, and a drawdown/capital-risk budget. Live order routing remains disabled until the user explicitly authorizes it after reviewing the evidence.
