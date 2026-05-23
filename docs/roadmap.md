# Roadmap

## Phase 1: Broker State

Goal:

Create a dependable source of truth for account and portfolio state.

Scope:

- connect to IBKR with `ib_async`
- fetch account summary
- fetch positions
- fetch open orders
- fetch recent executions
- normalize and persist snapshot

Exit criteria:

- one command produces a complete snapshot
- snapshot format is stable
- failures are explicit and logged
- repeated runs are idempotent from a storage perspective

## Phase 2: Portfolio Journal

Goal:

Turn raw snapshots and executions into trading memory.

Scope:

- position history
- realized and unrealized PnL tracking
- exposure by symbol and sector
- basic trading journal records

## Phase 3: Market Data

Goal:

Standardize price and fundamentals inputs used by analysis.

Scope:

- historical daily bars
- intraday bars if needed
- earnings calendar / key fundamentals
- local caching

## Phase 4: Strategy Engine

Goal:

Move your technical and fundamental logic into deterministic, testable modules.

Scope:

- screeners
- indicators
- ranking formulas
- candidate trade generation

## Phase 5: LLM Research

Goal:

Use the model as an analyst, not as the entire decision engine.

Scope:

- build a compact structured context package
- generate trade critiques and scenario analysis
- produce recommendation notes

## Phase 6: Execution Guard

Goal:

Constrain all order placement behind hard risk rules.

Scope:

- per-trade risk budget
- portfolio concentration rules
- duplicate exposure rules
- approval workflow

## Phase 7: Operator UI

Goal:

Make the system inspectable without reading raw files.

Scope:

- latest account state
- positions and open orders
- candidate trades
- approval queue

## Recommendation

Build Phase 1 fully before touching Phase 4 or 5.

If you skip that order, you will recreate the same fragility in a nicer wrapper.
