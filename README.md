# AxiomTrade

Phased redesign for a personal US-equities trading system built around IBKR.

## Development with uv

```bash
uv sync
uv run broker-state --help
```

To fetch a broker snapshot:

```bash
uv run broker-state \
  --host 127.0.0.1 \
  --port 4001 \
  --client-id 7 \
  --account U1234567
```

The command writes a normalized JSON snapshot under `data/broker_state/<account>/`.

For IB Gateway, make sure API access is enabled and `Download open orders on connection` is checked. If you connect locally, `127.0.0.1` should be allowed in Trusted IPs.

You can also use environment variables:

- `IB_HOST`
- `IB_PORT`
- `IB_CLIENT_ID`
- `IB_ACCOUNT`
- `IB_READONLY`
- `AXIOMTRADE_DATA_DIR`

The system is intentionally split into small, testable pieces:

1. Broker ingestion
2. Canonical trading state
3. Analytics and signal generation
4. LLM research and recommendation support
5. Execution planning
6. Human approval and guarded order placement

The goal is to avoid the current "scripts plus prompt" shape where brokerage data, analysis, and recommendations are tightly coupled and hard to audit.

## Design principles

- Treat IBKR as a source system, not the application core.
- Normalize all account, position, order, trade, and market data into an internal model.
- Separate deterministic computation from LLM reasoning.
- Keep live execution behind explicit risk checks and human approval.
- Build one vertical slice at a time.

## First build slice

Start with `broker_state`, not with signals or LLMs.

That slice should do only this:

- connect to IB Gateway / TWS
- fetch account balances
- fetch positions
- fetch open orders
- fetch recent executions
- normalize the data
- store a time-stamped snapshot locally

If this slice is reliable, every later component becomes simpler.

## Proposed build order

1. `broker_state`
2. `portfolio_journal`
3. `market_data`
4. `strategy_engine`
5. `llm_research`
6. `execution_guard`
7. `operator_ui`

See [docs/architecture.md](/Users/ashutosh/Projects/trading/axiomtrade/docs/architecture.md) and [docs/roadmap.md](/Users/ashutosh/Projects/trading/axiomtrade/docs/roadmap.md).
