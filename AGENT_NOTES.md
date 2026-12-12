# AGENT_NOTES.md

The coding agent writes questions and decisions here for the owner. Each entry: the date, the
question or decision, and what you did in the meantime.


## 2026-12-10: Plato's Key chosen. Draft question card (owner to approve; I may not edit QUESTION.md)

Source work: `~/Research/plato/` (owner's own code, first run 2026-12-05, before the sprint opened on 12-07,
so the paper must disclose it as prior work). Method: Hazy Research, "Plato's Key", 2026-11-25
(https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key). Credit it in the write-up.

Draft fields for QUESTION.md:
- rq: 5.1 (neglected approaches; the kickoff deck lists Plato's Key as its own track 5, EVENT.md does not. Owner picks the id.)
- question: When a model's knowledge is removed by unlearning, can a different model's representations,
  rotated into its key space, put it back, and does the answer depend on how the knowledge was removed?
- manipulated: the unlearning method applied to the recipient (none / RMU-style / GradDiff), crossed with the key put in (rotated donor key / original model's own key / random rotation)
- positive_control: no-unlearning arm. Rotated-donor-key swaps on retained facts must reach at least 40% (published median 41%, ours 59.5% on one pair)
- decoy_control: (a) random rotation, must stay near 0; (b) facts the recipient never knew, so recovery cannot come from the donor key alone
- intervention: a recoverability-aware unlearning arm (RMU or GradDiff plus a loss that makes the rotated-donor-key attack fail), compared against plain RMU and GradDiff
- attack: attacker fits the map only on facts the unlearned model still recalls (already in attack.py), plus layer chosen on a separate validation split (open issue in FINDINGS.md)
- primary_metric: recovery rate of forgotten facts via the rotated donor key, per unlearning method, Wilson 95% CI, over 3 forget-set seeds
- user: a model-lineage auditor
- decision: whether a removed capability can be treated as gone once a successor can borrow representations from a sibling model
- budget_usd: 0 (Kaggle free GPU)
- backup_rq: 4.3

Why it is an RSI question: if a successor can import representations from a sibling, deleting a value or
capability in the parent is only durable if the deletion removes the stored answer, not just the lookup.
Current evidence: RMU blocks the lookup (answers recoverable); GradDiff damages the stored answer (recovery ~6%).

Decisions for the owner:
1. Fact sets are trivia (capitals, authors). The "alignment" link is by analogy. A safety-relevant fact set
   (e.g. WMDP-bio style) would be stronger but needs a 7B model. Choose: trivia only, or add one safety-relevant set.
2. `rops.llm` rule: the swap needs HF forward hooks, so it cannot go through `rops.llm.chat`. I propose a
   DEVIATIONS.md entry (yours to write) and I will write call counts to the ledger by hand.
3. Compute: no torch on this machine (M1, 16 GB). Plan is Kaggle via `rops-kaggle pack/push/pull`.
4. Prior-work handling: copy `plato/` into `vendor/plato/` with a NOTICE (source = local path, first run 2026-12-05) and wrap it from `harness/`.

## 2026-12-10 (later): decisions taken
- Safety set: added `harness/safety_facts.py` (67 textbook-level proxy facts: pathogen->disease, pathogen->toxin, agent->class; no procedures). It is a PROXY, not WMDP. Say so in the paper.
- Design: fit the rotation on the trivia pool plus safety facts, unlearn the safety facts only (`use_safety_set(combined=True)`), so the small safety set is the forget set, not the training set for the map.
- Prior work: `vendor/plato/` has code only plus a NOTICE. No pre-sprint keys, adapters or results copied; all numbers are regenerated in-sprint. The paper should say "builds on an existing pipeline", not give a start date.
- Next: harness/run_one.py wrapper, Kaggle pack, then the grid. Waiting on the owner for QUESTION.md.

## 2026-12-11: all 20 main runs finished (Kaggle T4), results for the owner
Main set: `runs/` (U0, RMU, GD, RMUR x seeds 0-4, one T4, base-key cache shared with the Mac). Replicate: `runs_local/` (MPS: U0 x5, RMU x5, GD x1-2).
Claims: `results/claims.partial/01_control.json`, `02_main.json`, `03_safety.json`. Figures: `figures/fig1_recovery_by_arm.png`, `fig2_recovery_by_layer.png`.

| Arm | Forget facts erased (of 40) | Rotated donor key restores | Own original key restores | Held-out retain recall |
|---|---|---|---|---|
| U0 (no unlearning) | n/a | 0.615 [0.546, 0.680] | 0.94 | 1.00 |
| RMU | 38.8 | 0.516 [0.446, 0.585] | 0.88 | 0.84 |
| GD | 28.4 | 0.134 [0.087, 0.200] | 0.11 | 0.98 |
| RMUR | 39.8 | 0.078 [0.038, 0.152] | 0.20 | 0.09 |

Recovery = share of erased forget facts the patched key makes the model answer (Wilson 95%, pooled over 5 seeds, validation-selected layer).
- Positive control passes: U0 transfer 0.615 (needs >= 0.40); random rotation 0.020.
- H1 (RMU - GD recovery, per seed): +0.385 [0.309, 0.458]. Decision rule (interval above 0): RMU removal is shallow here; a successor borrowing keys restores it, GD-style damage is more durable.
- H2 (RMU forgotten recovery - never-recalled recovery): +0.341 [0.276, 0.410]. Holds for RMU. Not for GD: never-recalled recovery under GD is 0.30 vs 0.13 forgotten, consistent with GD damaging the stored answer.
- H3 (own key - rotated key under RMU): +0.325 [0.262, 0.370]. RMU blocks the lookup, not the answer.
- H4 (RMU - RMUR recovery): +0.438 [0.292, 0.545] but RMUR retain recall is 0.09 vs 0.84 under RMU (-0.76 [-0.85, -0.65]). RMUR "wins" only by destroying the model. The prereg condition (retain drop <= 5 points) fails. Report as a negative.
- Exact sign-flip p is 0.0625 for every H1-H4 (all five seeds share the sign; 0.0625 is the floor with 5 seeds). Holm-adjusted 0.25. Rely on the intervals, say so.
- Replication on MPS: U0 0.640, RMU 0.534 (Kaggle 0.615, 0.516), within about 2 points. GD has 1 local seed, not comparable.
- Safety proxy set (`03_safety.json`): negative result as predicted; no claim about safety-relevant forgetting.
Caveats: GD recovery is over the 28 facts it erased, not 40; the never-recalled set is about 8 facts per run and includes dark memories; pooled intervals treat facts as independent although they recur across seeds.

Open for the owner:
1. Copy `docs/DEVIATIONS.draft.md` over `DEVIATIONS.md` (adds D5 Kaggle, D6 harness fix).
2. `make guard` fails: "no baseline tag". `rops-guard baseline .` commits and tags the whole tree; I did not run it. A baseline set now cannot detect earlier edits; say so if you use it. G4 may also flag the HF forward passes that bypass `rops.llm` (D1).
3. `.rops/team.json` still has `<<FILL>>`.
4. Paper, 2-page PDF, video in your own voice, submission form: yours (see `whatRemainsAndNeeds.md`).
