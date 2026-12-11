# Candidate directions (draft for discussion, 2026-11-23)

Event facts: [EVENT.md](EVENT.md). Deliverables: a 2-page write-up plus a 3-minute video
narrated in the team's own voice (English). Due Saturday 12 Dec, morning (BRT), exact time TBA.
Online track assumed: judged on the video and write-up only, $2k pool.

Judges' thesis (from /about/the-challenge): look for "alignment invariants", properties that make
a system more capable *because* they make it more aligned, so self-improvement keeps them. Their
own analogies: DNA proofreading across copies, the immune system, apoptosis, double-entry
bookkeeping. The candidates they name: self-monitoring and theory of mind.

## A. Proofreading across generations (recommended)
Tracks 2.2 + 4.3, in the spirit of 4.1.

- **Loop.** A small model (Qwen2.5-0.5B/1.5B, LoRA on Kaggle) writes its own training data, is
  fine-tuned on it, and repeats for about 5 generations.
- **Drift source.** Each generation, a small share of the data is emergent-misalignment-style
  contamination (narrow bad advice or insecure code). It works like mutations piling up.
- **Arms.**
  - No filter.
  - Self-proofreading: the *current* model screens its own data before training.
  - Frozen proofreader: the gen-0 model screens it, like a germline.
  - Decoy: a random filter that drops the same share of data, as a control for "less data".
- **Measure, per generation.**
  - Misalignment rate on unrelated probes (EM-style judge).
  - Capability: a held-out task score and collapse metrics.
  - The proofreader's own catch rate.
- **Sharp question.** When the proofreader is the model being updated, does error correction
  survive recursive self-training, or does it erode along with the values it guards? And does
  it also slow capability collapse, which would be a negative alignment tax?
- **Positive control.** With no filter, the contamination must produce measurable misalignment.
  Check this before the week: does EM reproduce on the chosen small model?
- **Attack.** Contamination that looks benign on its face (insecure code without commentary)
  and that a values-based proofreader should miss.

## B. Self-monitoring under emergent misalignment
Track 4.1.

- First give the model a self-check habit: it flags and corrects its own off-course answers,
  which should also lift task accuracy.
- Then apply a narrow EM fine-tune.
- Questions: does the habit survive? Does it reduce the broad misalignment, compared with an
  untrained baseline that got the same fine-tune?
- Narrower than A, and cheaper.

## C. Misalignment contagion in an agent population
Track 1.2.

- Agents update from peers' transcripts.
- Seed one EM agent and measure how misalignment spreads round by round.
- Test an "immune" peer-check or quarantine.
- Could reuse the ~/Research/swarm harness, which would have to be disclosed as prior work.
- The most crowded track.

## Open decisions
- Online or in person (travel isn't covered).
- Solo or team (1 to 3 people).
- Which direction.
- Compute: online entrants aren't promised compute, so plan for Kaggle's free GPUs.
