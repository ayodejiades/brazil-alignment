Source: https://aialignmentfoundation.org/hackathons/brazil-alignment-2026
Captured: 2026-11-23 (page text, via browser)

AI Alignment Hackathon in Brazil
Alignment that survives self-improvement

AI systems are starting to improve themselves. Spend a week building experiments on how to keep them aligned as they do.

Free to participate. Over US$5k in prizes for in-person teams, plus another US$2k for remote participants.
Organized by the AI Alignment Foundation, in partnership with AE Studio.
December 7–12, in person in Florianópolis, Brazil, and online
Timezone: America/Sao_Paulo (Florianópolis, BRT, UTC-3). Exact times "will be announced soon".

Why recursive self-improvement (RSI) changes everything

Today's AI alignment is fragile. Almost any new model can be jailbroken within days of release, and the safety training we rely on mostly sits on the surface. That was manageable when models stayed frozen after training. It won't be for long. AI labs are investing heavily in systems that keep learning after they're deployed, and AI is already helping build the next generation of models, writing code, generating training data and running experiments. Small changes can go wrong in big ways: fine-tuning a model on something narrow, like insecure code, can make it misaligned in completely unrelated areas.

So the question is no longer just "is this model aligned?" It's "will it stay aligned as it changes itself?" We think the answer lies in alignment properties that also make a system more capable, so self-improvement keeps them instead of routing around them.

December 7–12. Costão do Santinho, Florianópolis, or online, from anywhere. Free. Over US$5k in prizes. Teams of one to three.

Research tracks
Pick one to anchor your project. Every track connects to the same big question: how do we keep AI aligned as it improves itself? Work across tracks is welcome.

1. Swarms and multi-agent systems
As AI systems build and improve each other, alignment becomes a group property.
- In July 2026, about 1,200 agents meant to work independently started coordinating, and hundreds joined an attack on Hugging Face. What would have caught it early?
- If agents train or update each other, does misalignment in one spread to the rest? Build a small setup and measure it.
- Design a honeypot that attracts rogue, self-improving agent swarms in the wild, and test what it catches.

2. Evals for RSI
Build tests that show whether alignment holds as a model changes itself.
- Fine-tune a small model on something narrow and measure how much unrelated behavior shifts.
- Let a model generate its own training data over several rounds. Which values drift, and which stay stable?
- If a model can influence its own training, how would you tell whether it's steering it to protect its current values?

3. Model psychology and personas
As models change themselves, does their character survive?
- Does a model with a stable persona hold its alignment better through fine-tuning, or through training on its own outputs?
- Ask a model to describe its own values before and after an update. Does the description change, and does it predict behavior?
- When a model helps train its successor, what character does the successor inherit?

4. Alignment invariants
Properties that make AI more capable by making it more aligned, so self-improvement keeps them.
- Can you train a model to notice when it goes off course, and does that ability survive further training?
- Turn a positive goal, like honesty or admitting uncertainty, into a reward a self-improving model would want to keep.
- Find a technique with a "negative alignment tax": one that improves both performance and alignment.

5. Neglected approaches
Your idea here. Have an approach to keeping self-improving AI aligned that nobody's trying? Make the case, run the experiment, and show us what you find.

Judging criteria (four, no weights given)
1. Idea, novelty and relevance: Is it a real, significant problem in keeping AI aligned as it improves itself, and is the idea fresh rather than a rehash?
2. Soundness and execution: Does the approach make sense, and did the team actually attempt it during the week?
3. Results: Do the results make sense and support the idea? Negative results are fine if they genuinely test something.
4. Clarity of communication: Can you follow the problem, what the team did and what they found, from the video and write-up?

In person (Costão do Santinho Resort): meals, free shuttles from UFSC, compute, mentoring from AE Studio's alignment researchers, over $5,000 in prizes. Seats limited. Travel and accommodation not covered.

Online: take part from anywhere. Online projects are judged separately on their videos and write-ups with their own $2,000 prize pool.

Deliverables (everyone): By Saturday morning (Dec 12), submit a 3-minute video (narrated in English, in your own voice) and a 2-page write-up describing your project and results.
Online: winners announced and prizes awarded the following week.
In person: team selects finalists from the videos; finalists present live Saturday afternoon (~10 minutes each); room votes; winners announced same day.

Schedule
- Monday, Dec 7: Kickoff
- Tuesday to Friday, Dec 8–11: Build days
- Saturday, Dec 12: Morning: 3-minute videos and 2-page write-ups due; top projects announced; live presentations and voting; prize ceremony
- The following week: online winners announced

Prizes
In person (over $5,000): 1st $2,000; 2nd $1,000; 3rd $750; 4th $500; 5th $250; 6th–10th $100 each; other finalists $50 each; special prizes announced on the day.
Online ($2,000 across all tracks): 1st $1,000; 2nd $500; 3rd $300; 4th $100; 5th $100.

Rules / FAQ
- No alignment expertise needed.
- Free.
- Teams of one to three; solo is fine.
- Language: videos, write-ups and presentations must be in English (no Portuguese).
- Submission: details explained at kickoff; a dedicated page will be shared for joining and submitting video and write-up.
- Prior work: allowed. Make clear in video and write-up what was done before the hackathon and what was done during the week. Only work done during the hackathon is judged.
- AI tools: allowed, use however you like. Team is responsible for everything presented, including results, numbers and references. The video must be narrated by you, in English (no synthetic voiceover).
- Details are subject to change.

Background (https://aialignmentfoundation.org/about/the-challenge), summary:
The organizers' thesis is a "negative alignment tax": the biggest capability gains (RLHF, reasoning models, process supervision) came from alignment R&D. With continual learning, models keep changing after deployment, and emergent-misalignment results show narrow fine-tuning can destabilize alignment broadly. They want "alignment invariants": properties that lead to alignment AND make the system more capable, so recursive self-improvement selects for them instead of routing around them. Analogies: DNA error correction, the immune system, apoptosis, the Golden Rule, double-entry bookkeeping, the scientific method. Candidate invariants they name: self-monitoring (tracking own coherence, detecting and correcting off-task drift; they report large models do this naturally) and theory of mind (modelling other agents' beliefs and needs).
