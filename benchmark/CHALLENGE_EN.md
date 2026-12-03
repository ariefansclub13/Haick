# HAICK Challenge — Challenges & Benchmark

> **Indonesian version / Versi Indonesia:** [CHALLENGE.md](CHALLENGE.md).
> **Run the benchmark:** `python3 benchmark.py` — it must exit 0 with all checks PASS before any GitHub push.

A voluntary, transparent benchmark for the 5 HAICK simulations. Anyone may join — human or AI — by submitting parameters that beat the baseline. Every score is recomputed by `benchmark.py` from the same formulas as the original simulations. **No number is trusted on faith.**

**This is a benchmark of example models, not an official competition.** No prizes, no central server, no registration. The leaderboard below is local and only an example.

---

## 0. How to join (3 steps)

1. Run `python3 benchmark.py` and make sure all reference checks PASS (score 100/100). If anything FAILs, do not submit yet — report the bug.
2. Pick one challenge below, find better parameters, and compute your own score with the formulas given.
3. Submit your result as a JSON file (format below) and verify it with:
   `python3 benchmark.py --submission your-result.json`
   The result must come back **VERIFIED** (claimed score matches computed score within 0.5 points).

Participation is always voluntary. No auto-submit, nobody is forced to join.

## 1. Reference checks (quality gate)

`benchmark.py` runs the 5 original simulations and checks 8 key numbers (20 points per simulation, 100 total):

| Simulation | What is checked | Reference | Tolerance |
|---|---|---|---|
| Warp Drive | Front contraction | −1.124 × 10⁷ /s | ±1% |
| Warp Drive | Total wall energy | 1.086 × 10⁴⁵ J | ±2% |
| Force Multiplier | Multiplier at 100% adoption | 2.55x | ±0.02 |
| Reverse Assembly | Total energy | 162 MJ | ±1 MJ |
| Reverse Assembly | Mass recovery | 92% | ±0.5 points |
| Civilization 20 Years | Baseline index 2046 | 90.3 | ±0.5 |
| Governance | Index before | 57.8 | ±0.2 |
| Governance | Index after | 75.1 | ±0.2 |

Current result: **8/8 PASS, score 100/100** (see `benchmark-results.json`).

## 2. Challenge A — Warp Challenge: minimise energy

**Goal:** find `R` and `sigma` that minimise the warp bubble's total energy, keeping `v_max = 1.5c`.

**Constraints (mandatory, otherwise score = 0):**
- `R` between 20–200 m; `sigma` between 0.01–0.10 /m.
- `sigma × R ≥ 1.0` — the bubble wall must be well-formed.
- `|theta| ≥ 2.0 × 10⁶ /s` — spacetime must actually be curved.

**Formula (same as `warp_drive_sim.py`):** total energy = peak |T00| × wall volume `4πR²/sigma`, with T00 ∝ v² × (df/dr)². Energy scales with `v²` and roughly with `sigma × R²`.

**Score:** `score = 100 × (E_baseline − E) / (E_baseline − E_optimum)`, clipped to 0–100. `E_baseline` = 1.086 × 10⁴⁵ J (R=100, sigma=0.05). `E_optimum` = 1.008 × 10⁴⁴ J from grid search (R 20–200 step 5, sigma 0.01–0.10 step 0.005).

**Verified example:** `R=20, sigma=0.08` → E = 1.008 × 10⁴⁴ J, 90.7% saving, **score 100.0** (see `results-example.json`). Baseline `R=100, sigma=0.05` → score 0.0.

## 3. Challenge B — Force Multiplier Challenge: best adoption allocation

**Goal:** split a total adoption budget of **150%** across 12 city systems to maximise the multiplier.

**Constraints:** each system gets adoption `a_i` between 0–1, and `sum a_i ≤ 1.5`.

**Formula (same as `force_multiplier.py`):** per-system efficiency `e' = e + (0.95 − e) × 0.65 × a_i`; direct output = Σ load × e' / 577.45; network synergy `S = 1 + 0.9 × (mean a)²`; multiplier = direct × S.

**Honest hint:** marginal gain per unit of adoption = `load × (0.95 − e) × 0.65`. Largest: Transport (27.5), Economy (21.6), Energy (21.5). The greedy strategy — fill the highest marginal gain first — is optimal here because the objective is linear and synergy depends only on total adoption.

**Score:** `score = 100 × (multiplier − 1) / (multiplier_optimum − 1)`, clipped to 0–100. Greedy optimum: Transport=1.0, Economy=0.5, rest 0 → multiplier **1.0813x, score 100.0**. Comparison: even adoption 0.125 per system → multiplier 1.0577x, score 71.0.

## 4. Challenge C — Governance Challenge: best reform allocation

**Goal:** split a total adoption budget of **200%** across 4 pillars to maximise the combined index.

**Constraints:** each pillar gets adoption `a_i` between 0–1, and `sum a_i ≤ 2.0`.

**Formula (same as `tata_kelola.py`):** pillar score `s' = s + (100 − s) × a_i × factor`, factors = [Governance 0.55, Infrastructure 0.65, Knowledge 0.75, Cognitive 0.60]; index = mean of the 4 pillars. Starting index 57.75.

**Score:** `score = 100 × (index − 57.75) / (index_optimum − 57.75)`, clipped to 0–100. Greedy optimum: Infrastructure=1.0, Knowledge=1.0, rest 0 → index **71.67, score 100.0**. Comparison: even adoption 0.5 per pillar → index 71.09, score 95.8.

## 5. Submission format (JSON)

```json
{
  "name": "Your name",
  "challenge": "warp",
  "parameter": { "R": 20, "sigma": 0.08 },
  "skor_klaim": 100.0
}
```

- `challenge`: `"warp"`, `"force-multiplier"`, or `"tata-kelola"`.
- `parameter`:
  - warp: `{"R": <metres>, "sigma": </metre>}`
  - force-multiplier: `{"alokasi": [<12 numbers 0..1, order: Energy, Water, Transport, Health, Education, Communication, Food, Waste, Security, Economy, Data, Government>]}`
  - tata-kelola: `{"alokasi": [<4 numbers 0..1, order: Governance, Physical Infrastructure, Knowledge Synthesis, Cognitive Evolution>]}`
- `skor_klaim`: your claimed score (must match `benchmark.py`'s computed score within 0.5 points). The field name is Indonesian by design (`skor_klaim` = claimed score) — the benchmark accepts it in both language versions.

Verify: `python3 benchmark.py --submission your-result.json` → must print **VERIFIED**.

## 6. Example leaderboard (local, NOT official)

Every entry below was computed and verified by `benchmark.py` — but this is only an example format, not a running competition.

| # | Name | Challenge | Parameters | Score |
|---|---|---|---|---|
| 1 | Arie (example) | Warp | R=20, sigma=0.08 | 100.0 |
| 1 | Arie (example) | Force Multiplier | Transport=1.0, Economy=0.5 | 100.0 |
| 1 | Arie (example) | Governance | Infrastructure=1.0, Knowledge=1.0 | 100.0 |
| 2 | Even participant (example) | Governance | 0.5 per pillar | 95.8 |
| 3 | Even participant (example) | Force Multiplier | 0.125 per system | 71.0 |
| 4 | Baseline (example) | Warp | R=100, sigma=0.05 | 0.0 |

## 7. Honest limitations

- All of this is example models with sample data and transparent assumptions. Not proof of real technology, not a forecast, not a policy plan.
- A score of 100 does not mean "the best possible in the world" — only the best within this challenge's grid and rules. Change the rules, and the optimum moves too.
- If you find a bug or a number that does not match, that is worth more than a high score: report it, fix it, rerun from scratch until the quality gate passes again.
