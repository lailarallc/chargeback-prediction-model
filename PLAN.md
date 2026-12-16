# chargeback-prediction-model — Current Work Plan

The current arc of work. Updated when the arc changes, not every
session. For session-by-session state, see HANDOFF.md.

---

## Goal — 2026-05-31

Build a complete, shippable Lailara portfolio piece proving that Cinderhaven's
chargebacks are predictable and ~60% preventable — from the "chargebacks aren't
random" reframe through an interpretable prediction model to a ranked prevention
roadmap, delivered as one or more interactive HTML pieces.

## Why this arc, why now

This is the portfolio's most technically ambitious piece and the predictive
bridge between Product Data Health Audit (cause) and Retailer Deduction Recovery
(effect). Building it now makes the causal argument across the whole portfolio
complete.

## Business question this arc answers

Which upstream data quality conditions will generate chargebacks, at what
probability and dollar value, so the brand can intervene before shipment?

## Confirmed scope

**In:**
- Cross-retailer reason-code harmonization engine (Move 1)
- Point-in-time feature engineering / historical data quality reconstruction (Move 2)
- Interpretable tree-based model + SHAP attribution (Move 3)
- Forward risk scoring on upcoming POs (Move 4)
- Capital-allocation prevention roadmap (Move 5)
- Interactive HTML portfolio deliverable(s) — story + methodology + outputs
- Cinderhaven Data Platform (Postgres) as SSOT

**Out:**
- Real-time pre-ship scoring integration (engagement work)
- Dispute automation (deduction-recovery territory)
- Actual data remediation (separate engagement)
- Black-box models (barred — interpretability mandated)

## Known constraint to solve in planning

`product_master` is current-state only. Point-in-time join must reconstruct
historical data quality from `distribution_log` auth/deauth dates and EDI
change signals. No shortcut to today's state.

## Tasks

- [x] Run /clarify to scope the first work arc (2026-05-31)
- [x] Run /office-hours to stress-test the approach (2026-05-31) — green light
- [x] Run /plan-ceo-review for product gate (2026-05-31) — ship it
- [x] Run /plan-eng-review for architecture gate (2026-05-31) — sound
- [x] Run /ce:brainstorm to produce the spec (2026-05-31) — docs/brainstorms/chargeback-prediction-requirements.md
- [x] Run /ce:plan to research and plan implementation (2026-05-31) — docs/plans/2026-05-31-001-feat-chargeback-prediction-suite-plan.md
- [x] Run /ce:work — U1: DB helper, EDA script, tests (2026-05-31)
- [x] Run /ce:work — U2: product_master_history in cinderhaven-data-platform (2026-05-31)
- [x] Run /ce:work — U3: reason-code harmonization engine (2026-05-31)
- [x] Run /ce:work — U4: point-in-time feature engineering (2026-05-31)
- [x] Run /ce:work — U5: model training + SHAP attribution (2026-05-31)
- [x] Run /ce:work — U6: forward scoring + prevention roadmap (2026-05-31)
- [x] Run /ce:work — U7: pipeline orchestration + JSON/CSV export (2026-05-31)
- [x] Run /ce:work — U8–U10: React app (Risk Ledger + Simulator) (2026-05-31)
- [x] Run /ce:work — U11: Cloudflare Pages deployment (2026-05-31)
- [x] Run /ce:work — U12–U15: Quarto reports (2026-05-31)
- [x] Run /ce:work — U16: GitHub Actions CI/CD (2026-05-31)

## Definition of done for this arc

- [x] Interactive HTML deliverable(s) published and visually complete
- [x] Model trained on Cinderhaven data, predictions validated (2026-06-01 — AUC=0.7485, $691K chargebacks, $485K preventable 70%)
- [x] Every risk score carries a plain-language attribution string
- [x] Prevention roadmap ranks root causes by dollar recovery value
- [x] Passes /ce:review and /qa (2026-06-01 — 15 bugs fixed; /qa 16/16 checks passed)
- [x] Lailara design system applied throughout

---

## Improvement arc — 2026-12-16

**Goal:** Improvement pass: fix the SHAP row misalignment for multi-line orders, correct stale CI wiring, fill in CLAUDE.md Stack.

**Why this arc, why now:** Scheduled /improve batch (2026-12-16); due 2026-12-22. Owner concerns taken from the 2026-09-23 audit and the 2026-12-06 HANDOFF (no interview). Audit found one new code defect (05_score SHAP realignment keyed on a non-unique order_id), stale client-mode CI comments and a hint that contradicts the org-secret rule, and a Stack section still all TBD. The Sept CRITICAL (sample Risk Ledger with CHP-RF/CHP-FZ lines presented as model scores) and the 37 vs 36 month window are owner-class and still open.

**Tasks:**
- [x] 05_score: realign SHAP rows by line position, not order_id; regression test (tests/pipeline/test_score_step.py)
- [x] client-mode.yml: v0.2.2 comment, lailarallc install URL, org-secret error hint
- [x] CLAUDE.md: Stack section from the actual code
- [x] Code review (ce-code-review, report-only) and fix its confirmed findings

**Out of scope (deferred, with reason):**
- Sample Risk Ledger (CHP-RF/CHP-FZ SKUs, 45 generated rows) shown as model scores: owner-class (what the live demo shows); golden-locked.
- "37 months" and x12/37 annualization vs canonical 36-month window: owner-class (moves the annualized figure).
- 07_export overwrites risk_ledger/simulator JSON with [] when 05_score finds no upcoming POs: tied to the sample-ledger ruling above.
- Pin requirements.txt: needs a DB pipeline run to confirm which versions reproduce AUC 0.699; not runnable here.
- Prior-chargeback-rate leakage (first-row dataset mean uses all labels; earlier shipments' labels can depend on chargebacks after the current ship date) and uncalibrated balanced-weight probabilities feeding dollar_exposure: methodology changes that move the AUC and exposure figures; owner-class.
- eda.py join columns: needs a live DB to verify.
- Vitest not run in CI: the only frontend workflow deploys on push; adding a gate there touches the deploy path.

**Definition of done:**
- tests/pipeline/test_score_step.py fails on the old 05_score.py and passes on the new one. (Done: verified both ways.)
- client-mode.yml names v0.2.2 everywhere, installs from lailarallc, and no longer suggests a repo-level secret. (Done.)
- CLAUDE.md Stack has no TBD. (Done.)
- Full pytest, golden, client-mode, drift gate and Vitest pass. (Done: 222 / 21 / 15 / clean / 8.)

---

## Arc history

[Arcs archived here as they complete]

---

## Improvement history

<!-- Entries are added by /improve — don't delete this section -->

### 2026-09-23 — Audit (health check only)
- **Findings:** 1 critical, 4 important, 5 nice-to-have
- **Top concerns:** The live app (chargeback.lailarallc.com) presents the 45-row Risk Ledger generated by scripts/generate_sample_json.py as model scores of "upcoming shipments", using SKU lines CHP-RF/CHP-FZ that do not exist in Cinderhaven (real lines: SC, AS, PS, DG, SB), and cites Model AUC 0.699 without the synthetic-label / real-AUC-~0.50 caveat the Quarto reports carry. The "37 months" window and x12/37 annualization in App.tsx and prevention_roadmap.qmd contradict the canonical 36-month window; balanced-weight GBM probabilities are uncalibrated yet feed dollar_exposure and "X% probability within 14 days" strings; requirements.txt is unpinned (AUC already drifted 0.7485 -> 0.6986).
- **Other:** HANDOFF.md last entry 2026-07-24 cites stale $693K/$505K figures and misses the Aug-Sep client-mode/font/OG work; CLAUDE.md Stack section still all TBD; README claims Vitest frontend tests but none exist (`npm test` exits 1); eda.py join queries reference nonexistent columns; client-mode.yml comment says v0.2.1 but pins v0.2.2 from the pre-org MsShawnP URL. 218/218 pytest pass; canonical drift gate clean; no secrets in history. Manual security/code/data pass replaced the automated reviews.
- **Action taken:** Audit only — no fixes this session
- **Next review:** 2026-12-22

### 2026-12-16 — Improvement pass
- **Trigger:** scheduled review (/improve batch 2026-12-16)
- **What was reviewed:** pipeline code (src/pipeline), tests, CI workflows, workflow files, secrets history (gitleaks), ce-code-review on the branch diff, hand data review of features/model/scoring/roadmap/export.
- **What was fixed:** 05_score SHAP realignment for multi-line orders (+ regression test); client-mode.yml pin comment, org URL and secret hint; CLAUDE.md Stack section; two code-review follow-ups (test now forces a reorder; comment wording).
- **Deferred:** sample Risk Ledger presented as model scores; 37 vs 36 month window; empty-PO export clobbering demo JSON; requirements pinning; prior-rate leakage and probability calibration; eda.py columns; Vitest in CI. Reasons in the 2026-12-16 arc above.
- **Next review:** 2027-01-13
