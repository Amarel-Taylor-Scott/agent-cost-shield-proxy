# agent-cost-shield-proxy

Deterministic budget firewall, runaway loop-breaker, and automatic model-tier fallback router for multi-agent LLM fleets (OpenAI, Anthropic, Cloudflare Workers AI, Bedrock).

## Why
Autonomous agent loops silently burn API budgets when stuck retrying identical tool calls or routing routine tasks to frontier models. `agent-cost-shield-proxy` enforces declarative JSON budget grids with zero external dependencies.

## Features
- **Sliding-window loop breaker:** Blocks repeated identical prompt fingerprints automatically.
- **Progressive tier downgrade:** Shifts `frontier -> mid_tier -> edge_fast` once a session crosses configurable budget ratios.
- **Hard fail-closed spend cap:** Guarantees session spend never exceeds your configured dollar ceiling.

## Quickstart
```bash
PYTHONPATH=src python3 -m agent_cost_shield.cli --tier frontier --input-tokens 50000 --output-tokens 10000
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License
MIT
