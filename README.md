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

## Live Hosted Sandbox & Architecture

Try the hosted multi-agent control plane and inspect the production architecture behind this budget firewall:

```text
Agent Request -> Prompt Fingerprint Loop-Breaker -> Budget Grid Evaluator -> Tier Router (frontier -> mid_tier -> edge_fast) -> Fail-Closed Spend Cap
```

- **Launch Live Sandbox:** [app.teleionlabs.com](https://app.teleionlabs.com) - try live multi-agent budget governance, tier fallback routing, and loop protection in a hosted workspace.
- **Platform Architecture & Overview:** [teleionlabs.com](https://teleionlabs.com) - see how `agent-cost-shield-proxy` fits into the broader Teleion multi-agent runtime.
- **Public Benchmarks & Portfolio:** [benchmarks.teleionlabs.com/portfolio/](https://benchmarks.teleionlabs.com/portfolio/) - verifiable latency, cost-control benchmarks, and open engineering releases.

## License
MIT
