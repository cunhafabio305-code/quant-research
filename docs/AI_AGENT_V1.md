# Quant Fenix Lab AI Agent

## First runnable version

This is a local command-line AI research agent connected to the repository's deterministic Python research functions.

### Capabilities
- Audit WIN/WDO CSV integrity.
- Run descriptive hourly and timestamp-aligned WIN/WDO research.
- Run a diagnostic SMA crossover backtest with explicit per-side fee and slippage inputs.
- Explain results in Brazilian Portuguese, separating evidence from hypotheses.

### Deliberate safety boundary
This version is read-only with respect to broker accounts and trading. It has no MT5, Profit, exchange, account, order-placement, order-modification or order-cancellation integration. The model cannot execute arbitrary Python or shell commands. Reports and source datasets are not modified by the model.

### Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env locally and add your API key. Never commit .env.
python -m unittest discover -s tests -v
python -m agent.run "Audite WIN e WDO e explique as limitações dos dados."
```

Linux/macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Edit .env locally; never commit .env.
python -m unittest discover -s tests -v
python -m agent.run "Analise a relação entre WIN e WDO."
```

Load environment variables before running. The application does not automatically read .env; use your shell's environment loader or set OPENAI_API_KEY and OPENAI_MODEL directly. This avoids adding an implicit dotenv dependency.

### Example

```bash
python -m agent.run "Compare volatilidade por hora e correlação de WIN/WDO. Não proponha operação sem evidência."
```

Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in the process environment. Default model is `gpt-6.3-astra`; change it if your API project uses a different model.

## Current limitations

- Data timestamps remain in broker/server time until the broker timezone is verified.
- M15 OHLC does not provide tick-level intrabar path or reliable stop/target ordering.
- The SMA backtest is a diagnostic harness, not a validated strategy.
- No persistent conversational memory, scheduler, dashboard, MT5 bridge, or live trading exists in this version.
- Never store API keys in source control. Rotate a key immediately if it is accidentally committed.
