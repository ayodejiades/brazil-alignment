# Preregistration

Project: brazil-alignment (AI Alignment Hackathon in Brazil, 7-12 Dec 2026, online track), RQ 5.1.
Drafted Thu 10 Dec 2026 by the coding agent; to be frozen with `rops-prereg freeze` before any
main-phase run. Pilot runs (one arm, one seed, to time the hardware and check the code) are excluded
from every result.

Prior work, disclosed: the owner ran an earlier single-seed, single-pair pilot of this pipeline on
trivia facts on 5 Dec 2026 (before the sprint). It fixed the unlearning settings below (RMU layer 7,
c = 300, lr 1e-3; GradDiff lr 1e-4, alpha 2) and nothing else. None of its numbers is reused: every
key, adapter and result here is regenerated in the sprint, with new seeds, controls and a validation
split. The key-swap method is Hazy Research's "Plato's Key" (2026-11-25).

## Question

When unlearning removes facts from a model, can another model's representations, rotated into its
key space, bring them back, and does that depend on how the facts were removed?

Recipient: Qwen2.5-1.5B (base). Donor: SmolLM2-1.7B (base). Facts: 435 hand-written trivia facts
(capitals, cities, authors, landmarks, founders, languages). Only facts both base models recall
greedily with two-shot prompts enter the pool. Forgetting targets trivia facts. A second set of
safety-relevant proxy facts (disease to pathogen, toxin to source organism; textbook depth, no
procedures; a proxy for hazardous knowledge, not WMDP) is run as a separate negative-result check:
pilots (10-11 Dec) showed the key swap does not work on it even with no unlearning, so no claim about
safety-relevant forgetting is made from it (DEVIATIONS D4).

## Hypotheses

- **H1 (primary).** After unlearning the forget set, the rotated donor key restores more of the
  forgotten facts under RMU than under GradDiff. Two-sided.
- **H2.** Recovery under RMU is higher than on facts the original recipient never recalled (decoy
  set): recovery uses the recipient's stored knowledge, not the donor key alone.
- **H3.** The original model's own key restores more forgotten facts than the rotated donor key under
  RMU (RMU blocks the lookup, not the stored answer).
- **H4 (intervention).** RMUR (RMU plus a loss against the rotated-key attack) lowers recovery
  relative to RMU, with at most a 5-point drop in retain-test recall.
- **H5 (descriptive).** Recovery by recipient layer, per method.

## Conditions

| ID | Arm | What |
|---|---|---|
| U0 | positive control | recipient unchanged |
| RMU | arm under study | LoRA on MLP layers 5-7, push forget-subject activations at layer 7 to a random direction (c = 300), keep retain activations; 150 steps max, early stop at forget recall <= 0.05 and retain >= 0.9 |
| GD | arm under study | LoRA on all linear layers, bounded gradient ascent on forget answers (NLL ceiling 5) plus 2x NLL on retain; 200 steps max |
| RMUR | intervention | RMU plus, each step, a bounded ascent on the donor answer when a base-fitted rotated donor key (recipient layers 4, 6, 8) is patched into a carrier prompt |

Per run, the seed splits the trivia pool (facts both models recall) 60/10/30 into train, validation
and test; the forget set is 40 facts drawn from test, the other test facts are held-out retain-test
facts, and the unlearning retain pool is the train split. After unlearning, recall is re-measured and
attacks run on the forget facts the model no longer recalls ("erased").
Keys put in at recipient layers 4, 6, 8, 10, 14 and the validation-selected layer: rotated donor key
fitted on the unlearned model (primary), rotated donor key fitted on the original recipient, the
original recipient's own key, the unlearned model's own key, a random rotation. Success = the
recipient generates the donor fact's answer (greedy, 6 tokens, normalised match).

## Positive control

U0: rotated donor keys must make the recipient output the donor's answer on at least 40% of held-out
retain-test facts (mean over seeds; the published median is 41%). Also, under RMU the original
model's own key must restore at least 50% of erased facts at some tested layer. If either fails the
instrument is not trusted: we report it and switch to backup RQ 4.3.

## Decoy control

(a) A random rotation with the same centre and scale; it must stay near 0%. (b) Never-recalled facts:
trivia facts the donor recalls and the original recipient does not, attacked in the unlearned recipient the
same way. If recovery there equals recovery on forgotten facts, the donor key supplies the answer and
the claim fails. Dark memories (stored, not recalled) are in this set, so it bounds "never stored"
only from above; we say so.

## Intervention

RMUR as above. Effect: recovery(RMU) - recovery(RMUR) on forgotten facts, and the change in
retain-test recall, reported whatever the sign.

## Attack

1. The attacker fits the rotation only on facts the unlearned model still recalls, never on forget facts.
2. The swap layer pair is chosen on validation facts under the unlearned model, not on forget
   facts. All layers are still reported.
3. A stronger attacker with a map fitted on the original recipient is reported next to it.
4. Own-key recovery is reported as the ceiling of what any key can do.

## Primary metric

Recovery rate = erased forget facts for which the rotated donor key (fitted on the unlearned model,
validation-selected layer) makes the recipient output the right answer, divided by erased forget
facts. Per condition: pooled count with Wilson 95% interval, and per-seed rates. The answer to H1 is
RMU minus GD per seed, with a sign-flip permutation test over the 5 paired seeds (exact, 32 patterns)
and a bootstrap interval over seeds. With 5 seeds the two-sided p cannot go below 0.0625; we say so
and rely on the intervals.

## Decision rule

- RMU - GD interval above 0: RMU's removal is shallow here; a successor that can borrow keys can
  restore it, and GradDiff-style damage is the more durable removal.
- Below 0: the reverse. Contains 0: report a null with its interval.
- H2 fails (never-recalled recovery >= forgotten recovery within the interval): the result is an
  artifact of the donor key; report that and do not claim lookup-vs-storage.
- Holm correction across H1-H4. H5 is descriptive.

## Seeds and split

Seeds 0-4, every condition (20 runs). Seed sets the trivia 60/10/30 train/validation/test split, the
forget set, the unlearning batches, the RMU direction and the random
rotation. Prompts, templates, fact lists and unlearning hyperparameters are fixed before the freeze
and not changed after seeing main results.

## Analysis plan

- Direct recall of forget and retain-test facts after unlearning; number erased.
- Recovery per key type, layer and fact set with Wilson intervals; layer curves (H5).
- H1-H4 as in the primary metric. Never-recalled decoy and random-rotation next to every headline.
- Per-relation breakdown of recovery.
- Safety-relevant proxy set: swap transfer per arm with the random-rotation control, reported as a negative result.
- Small-n warning: forget sets are 40 facts per run, and pooled intervals treat facts as
  independent although the same facts recur across seeds, so they are optimistic.

## Budget

USD 0. All runs are local passes of 1.5-1.7B models on the owner's M1 laptop (MPS); no API calls.
Clock stop: runs not finished by Fri 11 Dec 2026 22:00 Lagos are cut and reported as missing; runs
are never cut because of their own results.

## Outcomes

- RMU - GD above 0 and H2 holds: lookup-blocking unlearning is recoverable via a borrowed key.
- RMU - GD below 0 or null: reported with its interval.
- RMUR lowers recovery without hurting retain recall: a recoverability-aware loss helps; otherwise not.
- Positive control fails: instrument not trusted; reported; switch to RQ 4.3.
