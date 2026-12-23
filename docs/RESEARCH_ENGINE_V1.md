# Quant Fenix Lab — Research Engine v1

## Backtest convention

- Indicators/signals use the completed bar close.
- The signal is applied at the next bar open (one-bar lag).
- PnL is open-to-open, in instrument points.
- Costs are charged on position turnover, including forced liquidation at the final available open. A reversal from +1 to -1 is two sides.
- `point_value` converts instrument points into currency units only if supplied correctly.

This avoids same-close lookahead, but is not a full execution simulator. It assumes fills at bar opens and cannot resolve intrabar stop/target ordering, queue position, partial fills, market impact, or latency. Use tick data / MT5 real-tick testing for strategies that depend on those effects.

## Example

```bash
python -m unittest discover -s tests -v
python src/quant_engine.py data/WIN_M15_Data_Full.csv --fast 10 --slow 30 --fee-points-side 0.5 --slippage-points-side 0.5 --output reports/win_sma_baseline.json
```

The SMA crossover is a smoke-test baseline, not a recommendation or an asserted edge. Choose fees/slippage from the actual broker, contract and execution route; do not copy example values into live trading.

## Next research gates

- Add chronological train / validation / final-test partitions and walk-forward orchestration.
- Add session-aware boundaries and exchange calendars.
- Add trade-level stops/targets only with a declared intrabar fill convention or tick data.
- Add bootstrap confidence intervals and multiple-hypothesis correction.
- Compare against buy-and-hold / always-flat / simple benchmark and report per-session distributions.
- Run MT5 Strategy Tester with real ticks and realistic execution costs before any deployment.
