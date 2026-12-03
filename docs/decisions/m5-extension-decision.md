# M5 Extension Decision

## Feature implemented
Practice through the whole problem set, one problem at a time, and show the final score when every problem is finished. This extends the working Flask slice for US-03 (see correct and attempted counts).

## Evidence that defines the feature
- **Requirement:** FR-04. The system must show the number of correct answers and the number of problems attempted during a practice activity.
- **Story:** US-03 in `docs/product-backlog.md`.
- **Source evidence:** E-03 and E-05. The manual's Answer Checker (Operating Notes) and Memory Bank (Operating Notes) sections both show the score after the problems have been answered.
- **Reused logic:** `unfinished()`, `score()`, `parse_answer()`, and `PracticeSession` from `dataman/logic.py`, carried over from M4.
- **Why this feature:** my earlier Flask slice only served one fixed problem (`P1`), so I could not test whether a problem counts as attempted only once. This extension makes that criterion testable. It also addresses the gap I recorded in `m5-implementation-finding.md`, where the page had no way to move past a finished problem.

## Acceptance criterion tested
US-03 in `docs/product-backlog.md`. The criterion this extension made testable is the second one, because the earlier Flask slice served only one problem:

1. Given a learner starts a practice activity, when no problems have been answered, then the learner sees zero correct and zero attempted.
2. **Given a learner submits an answer to a problem for the first time during a practice activity, when the answer is checked, then the attempted count increases by one.** *(primary target)*
3. Given a learner submits a correct answer, when the answer is checked, then the correct count goes up by one.
4. Given a learner submits an incorrect answer, when the answer is checked, then the correct count does not change.

| Criterion | Evidence from my tests |
|---|---|
| 1 | C1: after an invalid `abc` entry on a fresh store, the page showed Correct 0 / Attempted 0 (no problem had been answered). |
| 2 | F3: `36` on `9 x 4` took Attempted from 1 to 2. F4: `1` on `12 / 3` took Attempted from 2 to 3. |
| 3 | F2: `56` took Correct from 0 to 1. F3: `36` took Correct from 1 to 2. |
| 4 | F1: `55` left Correct at 0. F4: `1` left Correct at 2. |

I also checked a related rule: a retry on the same problem does not raise the attempted count (F2, Attempted stayed at 1 after the second answer to `7 x 8`). 

## What changed
| Layer | Change |
|---|---|
| Flask (`app.py`) | `/` picks the first unfinished problem from `logic.unfinished()`. `/answer` looks up the problem by a hidden `problem_id` instead of using one fixed problem. |
| Business logic (`dataman/logic.py`) | No change. |
| State/data (`dataman/store.py`, `dataman_store.json`) | No change. |
| Template (`index.html`) | Hidden `problem_id` field, and a final-score screen when no problems remain. |

## Test results
Run in Codespaces against the running Flask app. Problems: `7 x 8` (56), `9 x 4` (36), `12 / 3` (4). The store was reset before each run.

**Feature evidence**
| Step | Action | Expected | Observed |
|---|---|---|---|
| F1 | Answer `55` on `7 x 8` | `Incorrect, try again.`, Try 2 of 2, Attempted 1 | Matched. Same problem, Try 2 of 2, Correct 0 / Attempted 1. |
| F2 | Answer `56` | `Correct.`, next problem, Attempted stays 1 | Matched. `9 x 4` at Try 1 of 2, Correct 1 / Attempted 1. The retry did not add an attempt. |
| F3 | Answer `36` | Next problem, Attempted 2 | Matched. `12 / 3` at Try 1 of 2, Correct 2 / Attempted 2. |
| F4 | Answer `1` on `12 / 3` | `Incorrect, try again.`, Attempted 3 | Matched. Try 2 of 2, Correct 2 / Attempted 3. The first answer to a new problem raised Attempted from 2 to 3. |
| F5 | Answer `2` | Correct answer revealed, round ends, final score shown | Matched. `The correct answer is 4.`, "All problems finished", `Final score: 2 right out of 3 tried.` |

**Change-impact evidence (behavior that worked before the extension)**
| Step | Action | Expected | Observed |
|---|---|---|---|
| C1 | Answer `abc` on a fresh problem | `Enter a whole number.`, no try spent | Matched. Try 1 of 2, Correct 0 / Attempted 0. |
| C2 | Answer `55`, then refresh the browser | Still Try 2 of 2 on the same problem | Try number and score held (Try 2 of 2, Attempted 1). The `Incorrect, try again.` message was no longer shown. |
| C3 | Stop and restart the server, reload | Still Try 2 of 2 | Try number and score held (Try 2 of 2, Attempted 1). No feedback message shown. |
| C4 | Answer `56`, then `cat dataman_store.json` | P1 has two attempts and a stored ending | Matched. Try 1: 55, wrong. Try 2: 56, correct. Ending: `second-try success`. The page moved on to `9 x 4`. |

## What I found
**Classification:** State/data problem that raises a design question.

The extension worked, and the earlier behavior held. Input checking, the two-attempt rule, and the stored ending all behaved as before (C1, C4), and the try number, the problem, and the counts survived a refresh and a server restart (C2, C3) because they are saved as attempt records. The one thing that did not survive is the feedback message. `Incorrect, try again.` appears once, right after the answer is submitted, and nothing stores it. A learner who reloads sees Try 2 of 2 with no hint of what happened on Try 1. I saw the same behavior in my M5 implementation finding, so it is not a one-off. It is a consequence of my M4 design, where the logic returns an outcome only at submit time.

The extension also exposed two source questions that my requirements do not answer. The manual's Answer Checker (Operating Notes) describes a round of ten problems, but my store seeds three, so what counts as a "round" is undecided (Q-06). The manual also gives no order for the problems, so I used the order the store returns them in.

## Decision
- **Kept:** the M4 logic and store, unchanged. The two-attempt rule, the input rule, and the counts stay in `logic.py`. Flask only selects the problem and shows the result.
- **Revised:** the route now picks the problem instead of using a fixed one, and each answer carries its own problem id so a stale form cannot land on the wrong problem.
- **Deferred:** storing the last outcome so a reload can show it; starting a new round after the final score (the only reset right now is deleting the store file); resuming across sessions (US-04, US-08). The restart result (C3) shows the store keeps attempts. It does not mean resume is a finished feature.
- **Next question:** should the last feedback be saved with the attempt, or derived from the saved attempts each time the page loads (for example, "your last answer, 55, was incorrect")? A separate question for stakeholders is how many problems make a round (Q-06).

## Persistence dependency
The behavior uses the supported state boundary (`JsonFileStore`). I did not add a database. Starting a new round and resuming practice both depend on deciding what saved practice includes (Q-01), so I did not build them.