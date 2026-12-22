# Initial WIN/WDO M15 descriptive scan

## Source data

- WIN: 9,483 bars, 2024-12-30 18:15 through 2025-12-30 18:00.
- WDO: 9,485 bars, 2024-12-30 18:15 through 2025-12-30 18:00.
- The source timestamps are not independently documented as Brasília time. Hour labels below are the literal clock hour stored in the files.

## Descriptive observations

The stored-hour mean candle range is largest at 10:00 for WIN (462.31 points) and at 09:00 for WDO (14.60 units). Both instruments show lower average candle ranges later in the stored session. This is a descriptive property of this sample, not proof that a particular hour offers a profitable entry.

A timestamp-aligned scan found 9,226 exact consecutive 15-minute intervals present in both files. The Pearson correlation between WIN and WDO open-to-open percentage returns on those intervals was -0.4939.

## Interpretation limits

- The correlation is descriptive and must not be interpreted as a causal relationship or a standalone trading signal.
- Intraday returns are serially dependent and volatility-clustered; a naive iid significance test would be misleading.
- The source data span approximately one year and may not cover enough distinct market regimes.
- Contract roll, continuous-series construction, broker timezone, daylight-saving mapping, and data provenance need explicit verification.
- No costs, slippage, liquidity, latency, order fills, or strategy rules are included in this descriptive scan.
- The existing `IsB3Open` / `IsUSOpen` fields are not used as ground truth.

## Reproduction

```bash
python -m unittest discover -s tests -v
python src/market_research.py --output reports/initial_market_scan.json
```

The generated JSON contains hourly mean/median candle ranges and the exact paired-return correlation. Keep this scan exploratory; any hypothesis must be tested on a later untouched period with realistic costs and walk-forward validation.
