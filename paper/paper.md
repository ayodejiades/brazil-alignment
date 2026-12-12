# Procrustes Key Transfer Recovers RMU-Unlearned Facts

## Abstract

If an AI system designs its successor, a capability removed from the parent stays removed only if the removal reaches the stored knowledge, not just the route to it. We test this with the key-swap method of Hazy Research's Plato's Key: a donor model's hidden state is rotated into the recipient's key space and patched in. On 40 trivia facts per run, 4 conditions and 5 seeds, RMU-style unlearning erased 38.8 facts on average, yet the borrowed key restored 0.516 of them (95% CI [0.446, 0.585]), against 0.615 before unlearning. Gradient-difference unlearning restored 0.134. A variant of RMU trained against the attack cut recovery to 0.078 but collapsed recall on untouched facts, so it fails its preregistered condition. A safety-relevant proxy set could not be tested. Five more seeds, added after these results and not preregistered, give the same ordering.

## 1. Introduction

A system that builds a successor can remove a capability from the parent and consider the matter closed. That is safe only if removal is durable, and unlearned knowledge can often be recovered (Deeb & Roger, 2024; Lynch et al., 2024). Plato's Key (Hazy Research, 2026) treats factual recall as a key-value lookup: the residual stream at the last subject token is a key that later layers read the answer from (Geva et al., 2021; Meng et al., 2022). If unlearning only damages the lookup, a rotated key from a sibling model should restore the fact. If it damages the stored answer, it should not.

Question: does unlearning survive a successor borrowing representations, and does that depend on how the facts were removed? Hypotheses H1 to H5 were preregistered and frozen as `prereg-v1` before the main runs.

## 2. Related Work

RMU (Li et al., 2024) steers hidden activations to a random vector on forget data, and gradient-difference methods ascend the loss on it. The rotation is orthogonal Procrustes (Schönemann, 1966).

## 3. Methods

The recipient is Qwen2.5-1.5B and the donor is SmolLM2-1.7B (Allal et al., 2025). The pool is 435 trivia facts that both models answer under a two-shot prompt. Each run splits them 60/10/30 into train, validation and test by seed; the forget set is 40 test facts, and held-out retain recall is measured on the other test facts. The key is the hidden state at the last subject token. We fit an orthogonal rotation and one scale from donor to recipient on facts the recipient still recalls, patch it in, and count a fact as restored if the recipient answers it. The layer pair is chosen on validation facts only.

The conditions are U0 (no unlearning, the positive control), RMU (LoRA on MLP layers 5 to 7), GD (bounded gradient difference), and RMUR (RMU plus a bounded ascent term against the rotated-key attack). Preregistered seeds 0 to 4 give 20 runs; seeds 5 to 9 (20 more) were added after seeing those results (D7). Table 1 and Figure 1 show the preregistered seeds. Controls are a random rotation, facts the original model never recalled, and the recipient's own original key as a ceiling. Rates use Wilson intervals; contrasts are paired per seed with an exact sign-flip test, a bootstrap interval, and Holm correction over H1 to H4.

## 4. Results

**Figure 1**

*Recovery of Forgotten Facts: Key Type, Decoy, Retain Trade-off and Layer*

![Figure 1 panels A to D](../figures/fig_panel.png)

*Note.* (A) Share of the 40 forget facts per run restored by each patched key, pooled over seeds, with Wilson 95% intervals; U0 shows baseline transfer because no facts are erased. (B) Rotated donor key on forgotten versus never-recalled facts (40 pooled facts). (C) One point per run: recovery against held-out retain recall. (D) Recovery by patched layer: RMU is lowest at layer 4 (0.402) and between 0.49 and 0.55 from layer 6 onward; GD stays between 0.09 and 0.13.

The positive control passes: in U0 the rotated key transfers 0.615 of held-out retain facts (95% CI over seeds [0.580, 0.667]) against a threshold of 0.40, and a random rotation gives 0.020. Table 1 gives the results for each condition.

**Table 1**

*Recovery and Retain Recall by Condition*

| Condition | Facts erased (of 40) | Rotated donor key restores | Own original key restores | Held-out retain recall |
|---|---|---|---|---|
| U0 | not applicable | 0.615 [0.546, 0.680] | 0.935 | 1.000 |
| RMU | 38.8 | 0.516 [0.446, 0.585] | 0.876 | 0.844 |
| GD | 28.4 | 0.134 [0.087, 0.200] | 0.113 | 0.978 |
| RMUR | 39.8 | 0.078 [0.038, 0.152] | 0.200 | 0.086 |

*Note.* Brackets give 95% Wilson intervals, pooled over 5 seeds. The own-key column is a ceiling at its best layer; the H3 contrast below takes both keys at the validation-selected layer.

RMU recovery exceeds GD recovery by 0.385 (bootstrap 95% CI [0.309, 0.458], H1). Under RMU the own original key restores 0.325 more than the rotated key (95% CI [0.262, 0.370], H3), and forgotten facts are restored 0.341 more often than never-recalled facts (95% CI [0.276, 0.410], H2; Figure 1B): the answer is largely intact and the lookup is blocked. Under GD the order reverses (never-recalled 0.300, forgotten 0.134), which fits GD damaging the answers it removes.

RMUR lowers recovery by 0.438 relative to RMU (95% CI [0.292, 0.545], H4), but held-out retain recall changes by -0.758 (95% CI [-0.854, -0.652]; Figure 1C). The preregistered limit was a drop of 5 points, so the intervention fails.

All four tests reach the smallest exact sign-flip p value possible with 5 seeds, p = 0.0625 (Holm-adjusted p = 0.25), so we report intervals and claim no significance at the 0.05 level.

Over all ten seeds (post hoc), RMU recovery is 0.496, GD 0.100 and RMUR 0.041, and the H1 to H4 differences are 0.398, 0.309, 0.362 and 0.467 (each Holm-adjusted p = 0.008). RMUR still loses retain recall. H4 uses 9 seeds, because one RMUR model recalled nothing to fit the rotation on.

## 5. Discussion and Limitations

Limits: the ten-seed extension was unplanned, so its p values are descriptive. We test one 1.5B pair, one RMUR setting and hyperparameters from one pilot seed. RMU and GD differ in loss, target modules and stopping rule, and erase different numbers of facts, so H1 compares the methods as configured. Over all 40 forget facts (post hoc) the gap remains: 0.500 against 0.095. Pooled intervals treat recurring facts as independent; contrasts are paired by seed. The never-recalled decoy is small (40 pooled facts) and may include facts the model stores but does not produce. Apple M1 replicates of U0 and RMU agree (0.640 and 0.534). On a safety-relevant proxy set the rotated key restores only 0.024 even without unlearning, so we make no claim there.

## 6. Conclusion

Under this attack, RMU-style removal is not durable, gradient-difference removal holds better, and the one defense we tried gave low recovery only by wrecking the model. A removal should count as done only after testing with keys borrowed from sibling models. Next: larger models, hazard benchmarks, and removal that clears the stored answer without hurting retain recall.

## Code and Data

Code, configs, preregistration, per-run results and claims: https://github.com/ayodejiades/brazil-alignment (preregistration `prereg-v1`: https://github.com/ayodejiades/brazil-alignment/tree/prereg-v1 ). All numbers come from `results/claims.json`. Deviations D1 to D7 are in `DEVIATIONS.md`. All experiments and numbers were produced during the hackathon, after the preregistration was frozen; only the pilot code in `vendor/plato/` (5 December 2026, which also chose the unlearning settings) predates it, and none of its results are reported.

## References

Allal, L. B., Lozhkov, A., Bakouch, E., Blázquez, G. M., Penedo, G., Tunstall, L., Marafioti, A., Kydlíček, H., Piqueres Lajarín, A., Srivastav, V., Lochner, J., Fahlgren, C., Nguyen, X.-S., Fourrier, C., Burtenshaw, B., Larcher, H., Zhao, H., Zakka, C., Morlon, M., ... Wolf, T. (2025). *SmolLM2: When smol goes big—Data-centric training of a small language model* (arXiv:2502.02737). arXiv. https://arxiv.org/abs/2502.02737

Deeb, A., & Roger, F. (2024). *Do unlearning methods remove information from language model weights?* (arXiv:2410.08827). arXiv. https://arxiv.org/abs/2410.08827

Geva, M., Schuster, R., Berant, J., & Levy, O. (2021). Transformer feed-forward layers are key-value memories. In *Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing* (pp. 5484–5495). Association for Computational Linguistics.

Hazy Research. (2026, November 25). *Plato's key* [Blog post]. https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key

Li, N., Pan, A., Gopal, A., Yue, S., Berrios, D., Gatti, A., Li, J. D., Dombrowski, A.-K., Goel, S., Phan, L., Mukobi, G., Helm-Burger, N., Lababidi, R., Justen, L., Liu, A. B., Chen, M., Barrass, I., Zhang, O., Zhu, X., ... Hendrycks, D. (2024). The WMDP benchmark: Measuring and reducing malicious use with unlearning. In *Proceedings of the 41st International Conference on Machine Learning* (Vol. 235). PMLR.

Lynch, A., Guo, P., Ewart, A., Casper, S., & Hadfield-Menell, D. (2024). *Eight methods to evaluate robust unlearning in LLMs* (arXiv:2402.16835). arXiv. https://arxiv.org/abs/2402.16835

Meng, K., Bau, D., Andonian, A., & Belinkov, Y. (2022). Locating and editing factual associations in GPT. *Advances in Neural Information Processing Systems, 35*, 17359–17372.

Schönemann, P. H. (1966). A generalized solution of the orthogonal Procrustes problem. *Psychometrika, 31*(1), 1–10. https://doi.org/10.1007/BF02289451

## Appendix A: Limitations and Dual-Use / Ethical Considerations

The attack restores facts that unlearning removed, so the technique could recover capabilities a developer meant to remove. We use trivia and small open models and release nothing aimed at hazardous knowledge. This work does not establish that the effect holds for hazardous knowledge or at larger scale. 

## LLM Usage Statement

Claude (Anthropic) drafted this paper from the project's claims file, and the author edited it. Claude also wrote the experiment harness and analysis scripts under the project's AGENTS.md playbook; the author set the question, the preregistration and the decisions on deviations.
