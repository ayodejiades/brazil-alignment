# 3-minute video script (read it in your own voice; change any wording you would not say)

About 360 words. No synthetic voiceover. Screen: show the named figure or file while you speak.

**0:00 Problem** (title on screen)
If an AI system builds its own successor, it might remove a capability and consider it gone. I tested whether that is true. Specifically: can a second model hand the capability back?

**0:30 Idea** (paper, Introduction)
The method comes from Hazy Research's post "Plato's Key". When a model recalls a fact, its hidden state at the subject works like a key. You can take that key from a different model, rotate it into this model's space, and patch it in. If unlearning only broke the lookup, the borrowed key should bring the fact back. If it damaged the stored answer, it should not.

**1:00 Setup** (paper, Methods)
The model that forgets is Qwen 2.5, 1.5 billion parameters. The donor is SmolLM2. I removed 40 trivia facts per run, with two unlearning methods, RMU and gradient difference, plus a no-unlearning control and a defense I designed. Ten seeds each, forty runs. The first five seeds were preregistered, with the hypotheses frozen before the main runs. I added the other five after seeing those results. The numbers I quote are from the preregistered five.

**1:30 Results** (Figure 1A, then Table 1)
The control works: without unlearning, the borrowed key transfers about 62 percent of facts, and a random rotation about 2 percent. RMU removed almost all the facts, 38.8 of 40, yet the borrowed key restored 52 percent of them. Gradient difference removed fewer, 28.4, but of those only 13 percent came back. With all ten seeds, the figures are 50 percent and 10 percent, so the gap holds.

**2:05 The defense that failed** (Figure 1C)
I trained a version of RMU against the attack. Recovery fell to 8 percent, but recall on facts it should have kept fell from 84 percent to 9 percent. It only worked by breaking the model, so I report it as a failure.

**2:25 Limits** (paper, Limitations)
Ten seeds, only five of them preregistered, one small model pair, trivia facts. My safety-related fact set could not be tested, because the key swap did not work on it even without unlearning. So I make no claim about hazardous knowledge.

**2:45 Takeaway and disclosure** (Conclusion, Code and Data)
Before calling a capability removed, test it with keys borrowed from sibling models. Before the hackathon I had a small pilot of this pipeline, which also chose the unlearning settings. Every number here was produced this week. Thank you.
