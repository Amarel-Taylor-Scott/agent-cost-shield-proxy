"""Unit tests for agent-cost-shield-proxy."""
from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from agent_cost_shield import cli
from agent_cost_shield.firewall import AgentCostShield

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestAgentCostShield(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads((REPO_ROOT / "config" / "default_budget_grid.json").read_text(encoding="utf-8"))

    def test_auto_downgrade_and_budget_block(self) -> None:
        shield = AgentCostShield(self.grid)
        d1 = shield.evaluate("s1", "frontier", "task-1", 200000, 180000)
        self.assertTrue(d1.allowed)
        self.assertEqual(d1.routed_tier, "frontier")
        d2 = shield.evaluate("s1", "frontier", "task-2", 200000, 10000)
        self.assertTrue(d2.allowed)
        self.assertEqual(d2.routed_tier, "mid_tier")
        self.assertEqual(d2.reason, "auto_downgraded_near_budget_cap")

    def test_remaining_budget_fit_and_hard_ceiling_block(self) -> None:
        shield = AgentCostShield(self.grid)
        first = shield.evaluate("s_cap", "frontier", "step-1", 300000, 100000)
        self.assertTrue(first.allowed)
        self.assertAlmostEqual(first.cumulative_session_usd, 3.0)
        fitted = shield.evaluate("s_cap", "frontier", "step-2", 300000, 100000)
        self.assertTrue(fitted.allowed)
        self.assertEqual(fitted.routed_tier, "mid_tier")
        self.assertEqual(fitted.reason, "auto_downgraded_to_fit_remaining_budget")
        blocked = shield.evaluate("s_cap", "edge_fast", "step-3", 40000000, 10000000)
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.routed_tier, "blocked")
        self.assertEqual(blocked.reason, "call_exceeds_remaining_budget")

    def test_runaway_loop_breaker_and_sliding_window(self) -> None:
        shield = AgentCostShield(self.grid)
        for _ in range(3):
            ok = shield.evaluate("s2", "edge_fast", "stuck-prompt", 500, 200)
            self.assertTrue(ok.allowed)
        blocked = shield.evaluate("s2", "edge_fast", "stuck-prompt", 500, 200)
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.reason, "runaway_loop_detected")

        for idx in range(10):
            progressed = shield.evaluate("s2", "edge_fast", f"distinct-step-{idx}", 100, 50)
            self.assertTrue(progressed.allowed)
        recovered = shield.evaluate("s2", "edge_fast", "stuck-prompt", 500, 200)
        self.assertTrue(recovered.allowed)

    def test_cli_outputs_json_decision(self) -> None:
        buf = io.StringIO()
        argv = [
            "agent-cost-shield",
            "--grid",
            str(REPO_ROOT / "config" / "default_budget_grid.json"),
            "--session",
            "cli-test",
            "--tier",
            "frontier",
            "--input-tokens",
            "10000",
            "--output-tokens",
            "2000",
        ]
        with patch.object(sys, "argv", argv), redirect_stdout(buf):
            rc = cli.main()
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertTrue(payload["allowed"])
        self.assertEqual(payload["routed_tier"], "frontier")

    def test_discovery_artifacts_and_ascii_hygiene(self) -> None:
        required = ["README.md", "SKILL.md", "ATTRIBUTION_AND_PRIOR_ART.md", "llms.txt", "LICENSE"]
        for rel in required:
            path = REPO_ROOT / rel
            self.assertTrue(path.is_file(), f"Missing required artifact: {rel}")
            content = path.read_text(encoding="utf-8")
            self.assertNotIn(chr(8212), content, f"Em-dash found in {rel}")


if __name__ == "__main__":
    unittest.main()
