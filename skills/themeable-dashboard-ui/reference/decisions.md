# Deciding well: challenge, guide, critique

Evidence tags: **A** page read in full (URL given); **B** search summary or directory listing; **declared** = this skill's own policy, not a sourced rule; NOT VERIFIED = not confirmed. Why this exists: gates and audits catch a screen built wrongly; nothing in them catches a screen built *correctly from the wrong brief* (a point made by the plugin87 `grill-me` skill, B). The expensive mistakes are decisions.

## 0. Two modes (pick from the user's words, say which you chose, let them switch)
- **Guided mode** (default when the user is not a designer or developer, or unsure): plain words, no tool names, no hex codes, no jargon without a one-line explanation. Never ask for something you can read from the files or the conversation. At most **5 questions per round** (declared); each one comes with your recommended answer, why, and what it would cost to be wrong. "I don't know" is a valid answer: choose the safest default, write it down as an assumption, and say how to test it.
- **Expert mode**: terse, technical, same challenge rules.
In both modes: **challenge once, record it, then respect the decision** (declared). The user owns the decision; your job is that it is made with open eyes. Record disagreement instead of arguing it again.

## 1. The challenge protocol (run before any design or code)
1. **Read before you ask.** Look for a brief, existing screens, a theme, a style guide, the user's materials. Every question you keep must be one the files cannot answer (plugin87 `grill-me`, B).
2. **Ask, don't tell.** Turn the user's claims into questions: "users want a dashboard" becomes "what will they finish with it, in what minute of their day?". A study by the UK AI Security Institute found that restating a claim as a question reduced agreeable answers more than a plain "do not be sycophantic" instruction, and that first-person statements ("I believe") provoked more agreement than third-person ones (B: https://www.aisi.gov.uk/blog/ask-dont-tell-reducing-sycophancy-in-large-language-models-2). Prompt-only fixes have limits (B: arXiv 2510.16727), which is why the rest of this protocol relies on evidence and an independent critic, not on good intentions.
3. **Challenge the premise.** Is a screen the right answer? Who is not in the room (users with low literacy, no data plan, shared phones, a different language)? Could paper, SMS, a call or a radio message do the job better? What happens if the tool is wrong, down or seen by the wrong person?
4. **Offer 2 or 3 options, recommend one.** For each: what you get, what it costs, what you give up, how reversible it is. Then: "I recommend X because Y; this would change my mind: Z".
5. **Put every unasked decision on the record as an assumption** (grill-me, B) with a way to test it and a date to revisit.
6. **Pre-mortem (practice, source not read):** "it is three months later and this failed: list the three most likely reasons". Turn each into a check or a kill criterion ("if fewer than X of Y people finish the task, we stop and rethink").
7. **Harm review for any tool that touches people at risk** (practice; the Core Humanitarian Standard's nine commitments to people affected by crisis are the sector reference, A: https://corehumanitarianstandard.org/the-standard/core-humanitarian-standard-on-quality-and-accountability, but the wording of the communication, feedback and complaints commitments was NOT VERIFIED): who could be harmed if this screen is seen, leaked, wrong or unavailable? Is consent real and in their language? Is there a way for affected people to complain or correct data, and does someone answer? Does the design shift risk onto the person with the least power?
8. **Deceptive design check.** Compare against the 18 deceptive patterns catalogued at https://www.deceptive.design/ (A): addictive design, comparison prevention, confirmshaming, currency confusion, disguised ads, fake scarcity, fake social proof, fake urgency, forced action, hard to cancel, hidden costs, hidden subscription, nagging, obstruction, preselection, sneaking, trick wording, visual interference. The site lists laws by region (GDPR, ePrivacy, UCPD, FTC Act and others) and says it is not legal advice; the DSA article on dark patterns and any FTC guidance were NOT VERIFIED. In crisis tools the common traps are preselection (consent boxes ticked for people), forced action (cannot proceed without sharing data) and trick wording.

## 2. The evidence ladder (say which rung every claim stands on)
1. **measured**: an instrument or test result (contrast ratio, task time, error count). 2. **user**: seen with real users doing real tasks. 3. **sourced**: a cited page. 4. **observed**: seen by the evaluator in a render or screenshot. 5. **heuristic-only**: rule of thumb, nobody saw it fail. 6. **assumed**: declared, untested.
Rules (declared): a costly or irreversible decision needs rung 1-3 evidence or is flagged; a usability finding of severity 3 or 4 needs rung 1, 2 or 4, never rung 5 or 6; a passing audit is never evidence of taste or fit; five users show *problems*, not rates (NN/g, A: https://www.nngroup.com/articles/usability-testing-101/).

## 3. Counter the biases that distort design decisions
- **Framing** (A: https://www.nngroup.com/articles/decision-framing-cognitive-bias-ux-pros/): the same result, "4 of 20 failed" versus "16 of 20 succeeded", led about 1,000 practitioners to support a redesign 51% versus 39% of the time. Countermeasures that page gives: resist snap judgments, say when data is insufficient (with n = 20 the true rate could be 58% to 93%), and restate the result in reverse and as a count of people.
- **Agreement** with whoever speaks last or loudest, and with the person who asked: separate the critic from the maker (section 5), require evidence for every finding, record dissent.
- **Confirmation, survivorship, sunk cost, authority** (named in practice; sources not read here): look for the case that would disprove the choice; ask who dropped out; price the future, not the past; ask what a newcomer would do.
- **Prioritisation scores** (RICE: reach, impact, confidence, effort; A: https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers/): the author says to use real measurements, that impact is hard to measure and effort is rough, and that the score is not a hard rule. Use scores to *compare*, never to *decide*; keep severity 3-4 findings and harm risks outside the scoring (they are not negotiable by effort). ICE, Kano and MoSCoW: NOT VERIFIED.

## 4. Question bank (pick only what changes the work)
| Area | Ask (plain words) | Why it matters |
|---|---|---|
| Purpose | What is the one thing a person must finish with this? In which minute of their day? | Everything else is decoration |
| Not served | Who will struggle most (language, reading, device, signal, fear)? Who is not in this conversation? | Design for the edge first |
| Evidence | What have you seen people do today (paper, calls, a spreadsheet)? What is the evidence people want this? | Wants stated in meetings are weak evidence |
| Alternatives | What if this were a paper form, an SMS or a call? | The best interface may be none |
| Content | What does it look like with zero, one and four hundred items? What is the longest real name or number? | Real data breaks tidy designs |
| Risk | What is the worst thing that can happen if this shows wrong, stale or private information? | Sets the privacy and confirmation level |
| Reversibility | Which actions cannot be undone? Which can? | Decides where to add friction |
| Words | Which words do people use? Which language first? | Labels are the interface |
| Success | How will we know it worked? What number would make us stop? | Turns hope into a test |
| Constraints | Deadline, budget, who maintains it, what must not change? | Honest trade-offs |
| Decision | Who decides, and by when? | Avoids endless review |
Stop asking when answers stop changing the plan.

## 5. Critique stage (separate the maker from the critic)
Run the critique **after** gates and audit are green, never instead of them, and **in a fresh context that has not seen the maker's reasoning** (a critic that read the argument reviews the argument, not the work and agrees too easily: plugin87 `critique` skill, B). The critic's stance is adversarial and evidence-bound: every finding names its evidence (a measured number, a file and line, a thing seen in a named screenshot, a user quote); "feels generic" is not a finding; a critique from source code alone must say it did not look at a render.
Structure (NN/g, A: https://www.nngroup.com/articles/design-critiques/): critique judges whether the design meets its stated objectives, not the designer; clear scope; agreed objectives first; a conversation, not a verdict; do not only list negatives and do not rush to solutions in the moment. Within each finding keep **observation** (what is there) apart from **interpretation** (why it matters), name **who is affected** in plain words, and give **at least one fix option**.
**Severity** uses Nielsen's 0-4 scale (A: https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/): 0 not a problem, 1 cosmetic, 2 minor, 3 major, 4 catastrophe (fix before release), judged from frequency, impact and persistence. **One evaluator's ratings are unreliable; the mean of about three is acceptable** (same page). Passes by the same model are correlated, so treat even three as hypotheses until a user sees the problem. Tool: `scripts/critique.py` validates findings (evidence required, severity 3-4 needs seen or measured evidence), merges independent passes, flags disagreement, and writes a plain-language summary.
Heuristics to review against: Nielsen's ten (A: https://www.nngroup.com/articles/ten-usability-heuristics/): visibility of system status; match between system and real world; user control and freedom; consistency and standards; error prevention (prevent high-cost errors first, then little frustrations); recognition rather than recall; flexibility and efficiency of use; aesthetic and minimalist design; help users recognise, diagnose and recover from errors; help and documentation. They are rules of thumb from 1994, not specific guidelines and not validated for emergency or low-literacy settings. Add the checks that heuristics miss: states (empty, loading, error, stale, offline), copy (verb first, errors say the fix), content under stress (long strings, one item, forty items), and the harm and deceptive-design reviews above.

## 6. Keep a decision log (the memory of why)
`scripts/decisions.py` records each decision with options considered, the choice, why, evidence rung, assumptions and how to test them, reversibility, who is affected, and when to revisit. `check` flags decisions with one option, no evidence, untested assumptions on costly choices, or no named affected people when data is sensitive. Re-read the log at the start of every session and after every test with users: assumptions that tests disproved are the most valuable entries.

## 7. Help non-technical users without talking down
- Start from their world: ask for what exists (a form in use, a screenshot, a spreadsheet, a message they send) instead of abstract requirements.
- Use words people use; show a small example of what you mean; avoid hex, tokens, WCAG or framework names unless they asked.
- Before building, give a five-line summary: what will be built, for whom, what you assumed, what you did not decide, what could go wrong. Ask "what is wrong or missing?" (not "is this ok?").
- Explain trade-offs as consequences ("this is faster for staff but riskier if a phone is lost").
- Offer to run the simplest real test without a lab: three to five people, one task each, say nothing, watch where they hesitate, write down their words (`ux-process.md`). A short script in plain words is enough.
- Report results the same way: what will go wrong for which people, how bad, the easiest fix; technical detail only on request.

## 8. What this method does not give you
It does not replace users, a screen reader, or a real device test. It cannot tell you what a community wants. It is not a legal review. The scores and severities are only as good as their evidence; where there is none, the honest output is "unknown, here is the cheapest test".
