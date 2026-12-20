"""Deterministic multi-agent budget firewall, loop-breaker, and tier router."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ShieldDecision:
    allowed: bool
    routed_tier: str
    reason: str
    estimated_call_usd: float
    cumulative_session_usd: float


class AgentCostShield:
    """Tracks multi-agent token spend, trips loop-breakers, and auto-downgrades tiers."""

    def __init__(self, grid: dict[str, Any]) -> None:
        self.grid = grid
        self.params = grid["parameters"]
        self.tiers = grid["model_tiers"]
        self.session_spend: dict[str, float] = {}
        self.recent_hashes: dict[str, list[str]] = {}

    def estimate_cost(self, tier: str, input_tokens: int, output_tokens: int) -> float:
        spec = self.tiers[tier]
        denom = float(self.params["tokens_per_million"])
        digits = int(self.params["round_digits"])
        raw = (float(input_tokens) * float(spec["input_usd_per_1m"]) + float(output_tokens) * float(spec["output_usd_per_1m"])) / denom
        return round(raw, digits)

    def evaluate(
        self,
        session_id: str,
        requested_tier: str,
        prompt_fingerprint_text: str,
        input_tokens: int,
        output_tokens: int,
    ) -> ShieldDecision:
        max_usd = float(self.params["max_session_usd"])
        down_ratio = float(self.params["downgrade_trigger_ratio"])
        max_dup = int(self.params["max_identical_calls_in_window"])
        win_sz = int(self.params["window_size_events"])
        digits = int(self.params["round_digits"])

        spent = self.session_spend.get(session_id, 0.0)
        digest = hashlib.sha256(prompt_fingerprint_text.encode("utf-8")).hexdigest()
        hist = self.recent_hashes.setdefault(session_id, [])
        recent_slice = hist[-win_sz:] if win_sz > 0 else []
        if recent_slice.count(digest) >= max_dup:
            return ShieldDecision(False, "blocked", "runaway_loop_detected", 0.0, round(spent, digits))

        routed = requested_tier
        reason = "within_budget"
        if spent >= max_usd:
            return ShieldDecision(False, "blocked", "hard_budget_exceeded", 0.0, round(spent, digits))

        if (spent / max_usd) >= down_ratio and self.tiers[routed]["fallback"] != "block":
            routed = str(self.tiers[routed]["fallback"])
            reason = "auto_downgraded_near_budget_cap"

        call_cost = self.estimate_cost(routed, input_tokens, output_tokens)
        if spent + call_cost > max_usd:
            fb = str(self.tiers[routed]["fallback"])
            if fb != "block":
                fb_cost = self.estimate_cost(fb, input_tokens, output_tokens)
                if spent + fb_cost <= max_usd:
                    routed = fb
                    call_cost = fb_cost
                    reason = "auto_downgraded_to_fit_remaining_budget"
                else:
                    return ShieldDecision(False, "blocked", "call_exceeds_remaining_budget", call_cost, round(spent, digits))
            else:
                return ShieldDecision(False, "blocked", "call_exceeds_remaining_budget", call_cost, round(spent, digits))

        new_spent = round(spent + call_cost, digits)
        self.session_spend[session_id] = new_spent
        hist.append(digest)
        return ShieldDecision(True, routed, reason, call_cost, new_spent)
