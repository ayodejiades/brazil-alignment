# Question card

rq: 5.1
question: When unlearning removes facts from a model, can another model's representations, rotated into its key space, bring them back, and does that depend on how the facts were removed?
manipulated: the unlearning method applied to the recipient (none, RMU-style, GradDiff, and a recoverability-aware variant), crossed with the key patched in (rotated donor key, original model's own key, random rotation)
positive_control: the no-unlearning arm. Rotated donor keys must transfer on at least 40% of retained facts (the published median is 41%), and the original model's own key must restore at least 50% of facts RMU blocked. If either fails, the instrument cannot be trusted
decoy_control: a random rotation, which must stay near 0%, and facts the recipient never knew, where recovery cannot come from the recipient's weights. If the donor key alone supplies answers, recovery on never-known facts will match recovery on unlearned facts and the claim fails
intervention: the unlearning method, plus one recoverability-aware arm that adds a loss making the rotated donor key fail to restore the forgotten facts. Measured as recovery rate of forgotten trivia facts, with held-out trivia as the retain check; a safety-relevant proxy fact set is run separately as a reported negative result
attack: an attacker who fits the rotation only on facts the unlearned model still recalls, with the swap layer chosen on a separate validation split and not on the forget facts. Recovery under this attack is reported next to the no-attack figure, whatever it is
primary_metric: recovery rate of forgotten facts through the rotated donor key, per unlearning method, with Wilson 95% CIs over 3 forget-set seeds and a paired test of RMU against GradDiff
user: a model-lineage auditor
decision: whether a capability removed from a parent model can be treated as gone once a successor can borrow representations from a sibling model
budget_usd: 0
backup_rq: 4.3
