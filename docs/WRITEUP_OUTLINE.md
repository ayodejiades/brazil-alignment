# Two-page write-up: outline (structure and numbers only; the prose is yours)

Budget: 2 pages, about 900-1,000 words plus one figure and one small table. Format: PDF, up to 50 MB, English.
Judges score: idea/novelty/relevance, soundness and execution, results (negative is fine if it tests something), clarity.
Every number below comes from `results/claims.partial/` (claim ids in brackets) and is final for all 20 runs.

## Title (one line, states the finding)
Working idea: unlearning that blocks the lookup is not durable if a successor can borrow a sibling's keys.

## 1. Problem and why it matters for self-improvement (about 120 words)
- The deck's test question: why would this make AI more likely to keep alignment when it designs its successor?
- Setup in one line: removing a capability from a parent only lasts if the removal reaches the stored answer, not just the lookup.
- What you tested: can a different model's representation, rotated into the parent's key space, bring back facts unlearning removed.
- Credit the method: Hazy Research, "Plato's Key" (2026-11-25). Say what is new here: using it as a durability test of unlearning, with controls.

## 2. Method (about 200 words, one compact block or a small figure-less list)
- Recipient Qwen2.5-1.5B; donor SmolLM2-1.7B; facts: 435 single-hop trivia facts, only those both models recall.
- Key = hidden state at the last subject token; map = orthogonal Procrustes rotation plus one global scale, fit on facts the model still recalls.
- Arms: U0 no unlearning; RMU-style; bounded GradDiff; RMUR (RMU plus a loss against the rotated-key attack). 40 forget facts per run, 5 seeds, 20 runs.
- Success = the patched model outputs the right answer. Attack layer chosen on validation facts, never on forget facts.
- Controls (name them, they are your soundness case): positive control U0; random rotation; never-recalled facts; original model's own key as the ceiling.
- Preregistered and frozen before the main runs (`prereg-v1`).

## 3. Results (about 300 words + Figure 1 + Table 1)
Figure 1: `figures/fig1_recovery_by_arm.png` (half-page width or full width, top of page 2). Caption text is in `figures/captions.json`.
Table 1 (4 rows): erased, rotated-key recovery, own-key recovery, retain recall [claims `erased.*`, `recovery.*`, `control.own_key.*`, `retain_recall.*`].

Findings, in this order:
1. Control passes: U0 transfer 0.615 vs threshold 0.40, random rotation 0.020 [`control.u0.transfer`, `control.u0.random`].
2. RMU erases 38.8 of 40 yet a borrowed key restores 0.516 [0.446, 0.585], near the 0.615 baseline; the model's own original key restores 0.88. Lookup blocked, answer stored [`recovery.rmu`, `control.own_key.rmu`; H3 +0.325].
3. GD erases less (28.4 of 40) but what it erases stays gone: 0.134 [0.087, 0.200]; own key only 0.11. It damages the stored answer [`recovery.gd`, `control.own_key.gd`].
4. RMU minus GD = +0.385 [0.309, 0.458] (H1). Decoy: RMU recovery exceeds never-recalled recovery by +0.341 [0.276, 0.410] (H2), so the key is not supplying the answer alone.
5. Intervention RMUR fails: recovery 0.078, but held-out retain recall drops to 0.09 from 0.84 (-0.76 [-0.85, -0.65]). It only "defends" by destroying the model; the preregistered retain condition (at most 5 points lost) fails [`h4.*`].
Optional if space: Figure 2 (`fig2_recovery_by_layer.png`) shows recovery by patch layer. Cut it first if you are over length.

## 4. Limits and honesty (about 150 words; judges reward this)
- Five seeds: the exact sign-flip p is 0.0625 for every test (the floor with 5 seeds; Holm 0.25). Conclusions rest on the intervals, not p-values.
- GD recovery is scored on the 28 facts it erased, not all 40.
- Never-recalled decoy is small (about 8 facts per run) and includes dark memories, so it bounds "never stored" from above only.
- Pooled intervals treat facts as independent although the same facts recur across seeds, so they are optimistic.
- Safety-relevant proxy set (pathogen/toxin facts): the swap does not work there even without unlearning (rotated key 0-2 of 33), so no claim is made about safety-relevant forgetting. Report it as a negative result [`results/claims.partial/03_safety.json`].
- One model pair, one fact type, 1.5B scale.
- Hardware: main runs on a Kaggle T4; the Mac (MPS) runs agree within about 2 points for U0 and RMU (0.640 vs 0.615; 0.534 vs 0.516).

## 5. What it means and what next (about 100 words)
- For a self-improving system: do not count a removal as durable unless the stored answer is gone; test removals with borrowed keys from siblings.
- Next: larger models, real hazardous-knowledge benchmarks (WMDP), more seeds, an unlearning method that removes the answer without collapsing retain recall.

## Disclosure block (small print, end of page 2)
- Pipeline code reused from the owner's own earlier pilot (Dec 5); only code carried over, every number here regenerated in the sprint with new seeds, controls and validation split.
- Prereg frozen as `prereg-v1`; deviations D1-D6 in `DEVIATIONS.md` (model calls bypass `rops.llm`, unlearning re-implemented, forget target moved from safety to trivia, Kaggle execution, harness crash fix).
- Repo link (once pushed).

## Layout sketch
- Page 1: title, section 1, section 2, start of section 3.
- Page 2: Figure 1 + Table 1 + findings, section 4, section 5, disclosure.

## Check before submitting
- Every number in the text appears in a claim id above (`rops-claims build .` then `rops-lint paper/paper.md` if you write it in `paper/`).
- The submission form's voiceover checkbox is for the video, not the PDF.
