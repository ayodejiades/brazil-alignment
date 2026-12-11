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
