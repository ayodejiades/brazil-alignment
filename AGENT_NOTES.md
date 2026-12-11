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
