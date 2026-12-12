# Deviations

## D1 (10 Dec 2026): model calls bypass `rops.llm`
AGENTS.md routes every model call through `rops.llm`. This experiment patches hidden states with
forward hooks in local Hugging Face models, which a chat interface cannot do, so `harness/run_one.py`
loads the models directly. The ledger records one nominal call per run (`calls_per_run = 1`). Cost is
USD 0; no external provider is called. Affects: ledger call counts do not reflect forward passes.

## D2 (10 Dec 2026): unlearning re-expressed as functions
`vendor/plato/unlearn.py` is a command-line script with a fixed seed and a forget set drawn from all
facts. The harness needs a per-seed forget set restricted to the safety facts and an extra arm (RMUR),
so `harness/unlearn_lib.py` re-implements the same two methods with the same settings instead of
editing the vendored script. Affects: the vendored `unlearn.py` is not executed.

## D3 (10 Dec 2026): disclosed prior pilot
An earlier single-seed trivia pilot (5 Dec 2026, before the sprint) chose the unlearning settings.
Its code is in `vendor/plato/`; its keys, adapters and results are not copied and not reported.

## D4 (11 Dec 2026): forget target changed from safety facts to trivia
The question card and an earlier draft of this file used a safety-relevant proxy set as the forget target.
Pilots (seed 99, excluded from results) showed: (1) with no unlearning the rotated donor key transfers 0-2 of
17 safety facts (62% on trivia), and the model's own key 2-3 of 17, so the swap has no working positive control on
that set (multi-token biomedical names at 1.5B); (2) RMU at the pilot settings erased the whole safety domain
including facts in its retain loss. Before the freeze, the forget target became trivia facts, as in the earlier
pilot. The safety set is kept as a reported negative result. QUESTION.md's `intervention` text mentions the
safety proxy set; the owner should edit it to match before the freeze.

## D5 (11 Dec 2026): main runs executed on a Kaggle T4, local runs kept as a replicate
The prereg budgets local MPS runs. A 5-hour stall (Mac clamshell sleep) and the time left led to the main grid being
run on a Kaggle Tesla T4 (CUDA, fp16) with the same `harness/run_one.py`, the same configs, and the same base-model key
cache (`runs/_cache`, computed once on the Mac), so the fact pools and splits are identical. Every arm is on the same
hardware. The earlier local runs (U0 x5, RMU x5, GD x2, MPS) are kept in `runs_local/` as a cross-hardware replication and
are not pooled with the main results. `rops-run grid` was not used for the Kaggle runs, so the ledger does not list them.
Affects: numeric details differ slightly between CUDA and MPS; the replication reports how much.

## D6 (11 Dec 2026): harness no longer crashes when unlearning collapses the model
RMUR collapsed the recipient in 3 of 5 seeds on the first Kaggle pass (held-out retain recall 0.00-0.27, against about 0.9
under RMU), leaving no recalled carrier facts. `run_one.py` then raised a KeyError when reading the primary metric. It now
records `metric: null` and finishes. Those seeds were rerun with the fixed harness. The design, hyperparameters and the
analysis are unchanged. RMUR's collapse is reported as a result (H4's retain condition fails), not hidden.

## D7 (12 Dec 2026): seeds 5-9 added after the five-seed results were seen
The prereg fixes seeds 0-4. With 5 seeds the exact sign-flip p cannot go below 0.0625. On 12 Dec, after seeing those
results, seeds 5-9 were added for all four arms, with the same harness, configs, settings and hardware (Kaggle T4).
Because the decision came after the first results, the 10-seed tests are not preregistered: the 5-seed results remain
the preregistered ones and are reported with them. All added seeds are reported whatever they show; if any run is
missing at submission, the 10-seed analysis is dropped rather than reported on a subset.
