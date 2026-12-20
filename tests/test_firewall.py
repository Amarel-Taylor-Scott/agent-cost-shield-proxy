"""Unit tests for agent-cost-shield-proxy."""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from agent_cost_shield.firewall import AgentCostShield


class TestAgentCostShield(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads(Path("config/default_budget_grid.json").read_text(encoding="utf-8"))

    def test_auto_downgrade_and_budget_block(self) -> None:
        shield = AgentCostShield(self.grid)
        d1 = shield.evaluate("s1", "frontier", "task-1", 200000, 180000)
        self.assertTrue(d1.allowed)
        self.assertEqual(d1.routed_tier, "frontier")
        d2 = shield.evaluate("s1", "frontier", "task-2", 200000, 10000)
        self.assertTrue(d2.allowed)
        self.assertEqual(d2.routed_tier, "mid_tier")

    def test_runaway_loop_breaker(self) -> None:
        shield = AgentCostShield(self.grid)
        for _ in range(3):
            ok = shield.evaluate("s2", "edge_fast", "stuck-prompt", 500, 200)
            self.assertTrue(ok.allowed)
        blocked = shield.evaluate("s2", "edge_fast", "stuck-prompt", 500, 200)
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.reason, "runaway_loop_detected")


if __name__ == "__main__":
    unittest.main()
