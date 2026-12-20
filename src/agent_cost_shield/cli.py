"""CLI demo for agent-cost-shield-proxy."""
from __future__ import annotations

import argparse
import dataclasses
import json
from pathlib import Path
from agent_cost_shield.firewall import AgentCostShield


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate multi-agent LLM calls against a budget & loop firewall.")
    parser.add_argument("--grid", default="config/default_budget_grid.json")
    parser.add_argument("--session", default="demo-agent-1")
    parser.add_argument("--tier", default="frontier")
    parser.add_argument("--input-tokens", type=int, default=20000)
    parser.add_argument("--output-tokens", type=int, default=4000)
    args = parser.parse_args()

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    shield = AgentCostShield(grid)
    dec = shield.evaluate(args.session, args.tier, "summarize quarterly filings", args.input_tokens, args.output_tokens)
    print(json.dumps(dataclasses.asdict(dec), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
