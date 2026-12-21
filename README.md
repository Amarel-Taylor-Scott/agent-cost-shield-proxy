# agent-cost-shield-proxy

Deterministic budget firewall, sliding-window runaway loop-breaker, and automatic model-tier fallback router for multi-agent LLM fleets (Cloudflare Workers AI, OpenAI, Anthropic, AWS Bedrock).

## Why

Autonomous agent loops silently burn API budgets when stuck retrying identical tool calls or routing low-contention tasks to frontier models. `agent-cost-shield-proxy` enforces declarative JSON budget grids (`config/default_budget_grid.json`) in pure Python 3.10+ standard library code with zero third-party dependencies and zero local model daemons.

## Key Capabilities

- **Sliding-window loop breaker:** Hashes prompt and tool-call fingerprints with SHA-256 over a bounded event window (`window_size_events`) and trips `runaway_loop_detected` once duplicate calls reach `max_identical_calls_in_window`.
- **Progressive tier downgrade:** Shifts `frontier -> mid_tier -> edge_fast` automatically once cumulative session spend crosses `downgrade_trigger_ratio` or when a single call requires a lower-cost fallback tier to fit within the remaining session budget.
- **Hard fail-closed spend cap:** Guarantees cumulative session spend never exceeds `max_session_usd`, returning deterministic `ShieldDecision` receipts.
- **Analog Org Brain compatibility:** Pairs naturally with continuous `0-100` Confidence, Signal Strength, and Contention scores - routing grounded low-contention lookups to `edge_fast` while reserving `frontier` budget for high-contention escalations.

## Quickstart

```bash
PYTHONPATH=src python3 -m agent_cost_shield.cli --tier frontier --input-tokens 50000 --output-tokens 10000
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Architecture & Repository Artifacts

```text
Agent Request -> SHA-256 Loop-Breaker -> Declarative Budget Grid -> Tier Cascade (frontier -> mid_tier -> edge_fast) -> Fail-Closed Spend Cap
```

- [SKILL.md](SKILL.md): Agent skill specification, budget grid axes, and verification commands.
- [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md): Clean-room originality notice and prior-art citations.
- [llms.txt](llms.txt): Machine-readable discovery index for agents and crawlers.
- [config/default_budget_grid.json](config/default_budget_grid.json): Declarative model-tier pricing and session threshold grid.

## Companion Analog Org Brain Ecosystem

- **Teleion Labs Analog Org Brain Platform:** [teleionlabs.com](https://teleionlabs.com/) - managed edge context vaults, `0-100` epistemic signal weighting, and multi-agent MCP memory.
- **Org Brain Readiness & Contention Grader:** [app.teleionlabs.com/grader](https://app.teleionlabs.com/grader) - evaluate organizational memory contention, signal freshness, and cost exposure.
- **Plans & Value-Metric Packaging:** [app.teleionlabs.com/pricing](https://app.teleionlabs.com/pricing) - Free Sandbox, Pro, Team, and Multi-Client Agency vaults indexed by Weighted Context Signals.
- **Open-Core Org Brain Generator:** [github.com/Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) - pure-stdlib workspace generator across 7 composable presets and `0-100` analog epistemic scoring.
- **Public Benchmarks & Portfolio:** [benchmarks.teleionlabs.com/portfolio](https://benchmarks.teleionlabs.com/portfolio/) - reproducible latency and cost-governance evaluations.

## License

MIT License. See [LICENSE](LICENSE).
