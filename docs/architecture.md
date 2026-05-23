# Architecture

## Problem with the current pattern

The common failure mode in trading automation is mixing together:

- broker connectivity
- raw account state
- analysis scripts
- narrative prompts
- trading recommendations
- order placement

That makes it hard to answer basic questions:

- What exactly did the model see?
- Was the recommendation based on stale or partial state?
- Which parts are deterministic and testable?
- What prevented a bad order from going out?

## Target architecture

```text
IB Gateway / IBKR
        |
        v
broker connector  --->  snapshot store  --->  canonical domain models
                                            |
                                            +--> analytics / signals
                                            |
                                            +--> portfolio journal
                                            |
                                            +--> LLM research context builder
                                            |
                                            +--> execution planner
                                                           |
                                                           v
                                                   risk / policy guard
                                                           |
                                                           v
                                                    human approval
                                                           |
                                                           v
                                                     order router
```

## Core services

### 1. Broker connector

Responsibilities:

- connect to IBKR through IB Gateway
- fetch raw account, position, order, and execution data
- map raw objects into internal models
- retry and handle transient broker/API issues

Non-responsibilities:

- computing signals
- prompting LLMs
- making trade decisions

### 2. Snapshot store

Purpose:

- persist every broker pull as a time-stamped snapshot
- make the system replayable and auditable

Minimum storage options:

- JSON files per run for early development
- SQLite for normalized local history once stable

### 3. Canonical domain layer

This is the center of the system. Everything else should consume the same internal shapes.

Suggested entities:

- `AccountSnapshot`
- `PositionSnapshot`
- `OpenOrderSnapshot`
- `ExecutionFill`
- `Holding`
- `CandidateTrade`
- `TradeIntent`
- `RiskDecision`

### 4. Analytics and signal layer

Responsibilities:

- compute technical indicators
- compute fundamental metrics
- produce deterministic signal objects

Output should be structured, not prose.

Example:

```json
{
  "symbol": "AAPL",
  "technical": {
    "trend": "up",
    "rsi_14": 61.2,
    "atr_14": 3.12
  },
  "fundamental": {
    "revenue_growth_yoy": 0.08,
    "gross_margin": 0.46
  },
  "signals": [
    "above_50dma",
    "earnings_quality_stable"
  ]
}
```

### 5. LLM research layer

Use the LLM for interpretation, prioritization, and explanation. Do not use it as the primary system of record.

Recommended responsibilities:

- summarize structured context
- compare candidate opportunities
- explain scenario risks
- generate research notes
- critique a proposed trade intent

Avoid giving the LLM direct authority to place orders.

### 6. Execution planner

Turn recommendations into a strict schema.

Example fields:

- symbol
- side
- thesis
- entry zone
- stop
- take profit
- max position size
- max dollar risk
- confidence
- time horizon

### 7. Risk and policy guard

This layer should reject trades that violate hard rules regardless of strategy or LLM output.

Examples:

- exceeds per-trade loss budget
- exceeds portfolio concentration
- duplicates existing exposure
- places trades during forbidden windows
- missing stop or invalid order parameters

### 8. Human approval

Even if you later automate more, early versions should require explicit approval before order submission.

### 9. Order router

Final narrow layer that translates approved intents into IBKR orders.

It should be intentionally boring.

## Recommended operating model

Use two modes:

### Research mode

- fetch latest broker state
- refresh market and fundamentals
- compute signals
- build ranked opportunities
- ask LLM for critique and prioritization
- write output to journal / dashboard

### Execution mode

- load a proposed trade intent
- re-validate current broker and market state
- run policy checks
- require approval
- submit order
- record resulting order IDs and fills

This separation matters. Research can be broad and exploratory. Execution should be narrow and strict.

## First slice

Build only `broker_state` first.

Inputs:

- IB Gateway connection details

Outputs:

- one normalized snapshot of account state

Deliverables:

- connector module
- internal schemas
- persistence
- CLI command to fetch and save snapshot
- tests for schema mapping

Do not mix in:

- screeners
- indicator libraries
- LLM prompts
- order placement

## Why this order

Your current pain likely comes from weak boundaries. If state ingestion is unreliable or inconsistent, every downstream recommendation becomes suspect. Fixing the base layer first removes that uncertainty.
