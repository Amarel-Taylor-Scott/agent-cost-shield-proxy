# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** written for `agent-cost-shield-proxy` under the MIT License ([LICENSE](LICENSE)). No third-party source code is copied or vendored into `src/` or `config/`.

Where architectural patterns, cost-routing concepts, or hashing primitives draw on established public scholarship, engineering literature, or open standards, credit is explicitly attributed below:

| Concept Used in This Project | Foundational Author(s) / Standard | Reference | How Our Implementation Differs |
| :--- | :--- | :--- | :--- |
| Cryptographic Prompt Fingerprinting (`SHA-256`) | National Institute of Standards and Technology | NIST FIPS PUB 180-4 (2015), *Secure Hash Standard (SHS)* | Accessed strictly through Python stdlib `hashlib.sha256` to fingerprint prompt payloads inside a per-session sliding window. |
| Circuit Breaker & Fail-Closed Shedding | M. T. Nygard | *Release It! Design and Deploy Production-Ready Software* (2007) | Adapted into a zero-dependency token-spend state machine emitting typed `runaway_loop_detected` and `hard_budget_exceeded` decisions. |
| Cascading Model Tier Routing | L. Chen, M. Zaharia, J. Zou | *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance* (2023) | Implemented as a deterministic, zero-LLM declarative JSON tier cascade (`frontier -> mid_tier -> edge_fast -> block`) governed by spend ratios and remaining budget fit. |
| Sliding-Window Admission Control | Network & systems admission control literature | IETF RFC 2697 / bounded event-window rate limiting | Uses an exact event-count sliding slice (`window_size_events`) to halt repetitive agent retry loops before upstream API calls fire. |
| Declarative Configuration Settings Grids | Teleion Labs open-core engineering pattern | `oss.agent_cost_shield.grid.v1` (`config/default_budget_grid.json`) | Externalizes all thresholds, token denominators, rounding precision, and per-tier pricing into JSON with zero hardcoded magic literals in operational logic. |

## Anti-Plagiarism & Clean-Room Policy

1. **Zero copy-paste source reuse:** Every module in `src/` and `tests/` is authored from first principles using only the Python 3.10+ standard library.
2. **Explicit prior-art credit:** Foundational papers, books, and public standards are cited transparently whenever architectural patterns are adapted.
3. **No deceptive endorsements:** References to model provider tiers (such as OpenAI, Anthropic, Cloudflare Workers AI, or AWS Bedrock) describe generic token-pricing slots and do not imply vendor affiliation or endorsement.
4. **License preservation:** Downstream redistributions must retain the root `LICENSE` copyright and permission notice.
5. **Deterministic accounting transparency:** Reported USD figures from `estimate_cost` reflect declarative per-million token rates configured in the caller's budget grid rather than live billing-API invoices.

## Reporting an Attribution Issue

If any file, reference, or concept appears missing an appropriate credit or overlaps an upstream license obligation, please open an issue in the repository tracker with the file path, reference details, and suggested notice text so it can be addressed promptly.
