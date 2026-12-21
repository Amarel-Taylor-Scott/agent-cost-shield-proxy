---
name: agent-cost-shield-proxy
description: Pure-stdlib deterministic multi-agent LLM budget firewall, SHA-256 sliding-window runaway loop-breaker, and progressive model-tier fallback router governed by declarative JSON budget grids.
---

# agent-cost-shield-proxy

Use this skill when wrapping multi-agent LLM or MCP tool-calling loops in a deterministic, fail-closed USD spend firewall that trips on repeated identical prompt fingerprints and cascades requests across `frontier -> mid_tier -> edge_fast` model tiers before session ceilings are breached.

## Scope and Guarantees

- Pure Python 3.10+ standard library only (`hashlib`, `dataclasses`, `json`, `argparse`): zero third-party packages, zero local model daemons, and zero network calls.
- All spend ceilings, downgrade ratios, sliding-window bounds, token denominators, rounding precision, and per-tier input/output token rates resolve from a declarative JSON grid (`config/default_budget_grid.json`).
- Fail-closed admission guarantees `cumulative_session_usd <= max_session_usd` across every evaluated request.
- Complements continuous `0-100` Analog Org Brain Context Signals by enforcing hard cost envelopes around high-contention escalations while routing routine context lookups to fast edge tiers.

## Declarative Budget Grid Parameters (`oss.agent_cost_shield.grid.v1`)

- `max_session_usd`: Hard cumulative session spend cap in USD.
- `downgrade_trigger_ratio`: Fraction of `max_session_usd` at which requests shift proactively to the configured fallback tier.
- `max_identical_calls_in_window`: Maximum identical SHA-256 prompt fingerprints tolerated inside the active sliding window before returning `runaway_loop_detected`.
- `window_size_events`: Sliding history window length retained per `session_id`.
- `tokens_per_million` and `round_digits`: Deterministic cost-accounting denominator and decimal precision.
- `model_tiers`: Per-tier `input_usd_per_1m`, `output_usd_per_1m`, and `fallback` target (`mid_tier`, `edge_fast`, or `block`).

## CLI and Python Usage

```bash
PYTHONPATH=src python3 -m agent_cost_shield.cli \
  --grid config/default_budget_grid.json \
  --session demo-agent-1 \
  --tier frontier \
  --input-tokens 20000 \
  --output-tokens 4000
```

```python
import json
from pathlib import Path
from agent_cost_shield.firewall import AgentCostShield

grid = json.loads(Path("config/default_budget_grid.json").read_text(encoding="utf-8"))
shield = AgentCostShield(grid)
decision = shield.evaluate(
    session_id="agent-session-01",
    requested_tier="frontier",
    prompt_fingerprint_text="synthesize high-contention context signals",
    input_tokens=40000,
    output_tokens=8000,
)
```

## Conformance Verification

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
