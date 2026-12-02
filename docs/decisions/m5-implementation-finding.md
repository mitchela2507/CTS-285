# M5 Implementation Finding

## What I built
Slice: US-02 (retry after an incorrect answer) and US-03 (correct and attempted counts), tracing to FR-03 and FR-04.

| Responsibility | Where it lives |
|---|---|
| Flask entry point and routes | `Module 5/minimal-flask-app/app.py` |
| Reusable business logic | `Module 5/minimal-flask-app/dataman/logic.py` (carried forward from M4, unchanged) |
| Data/state boundary | `Module 5/minimal-flask-app/dataman/store.py` (`JsonFileStore`, carried forward from M4, unchanged) |
| Browser interface | `Module 5/minimal-flask-app/templates/index.html` |

## Acceptance criterion tested
US-02: "Given a learner has been told an answer is incorrect, when the learner wants to try again, then the same problem is still available to answer." I also tested the two-attempt rule from my M4 design decision: after a second incorrect answer the correct answer is revealed and no further retry is offered.

## Test evidence
Run in Codespaces against the running Flask app, problem `7 x 8`, answer 56.

| Step | Action | Expected | Observed |
|---|---|---|---|
| 1 | Submit `abc` | `Enter a whole number.`, still Try 1 | Matched |
| 2 | Submit `55` | `Incorrect, try again.`, Try 2 of 2, same problem | Matched |
| 3 | Refresh the browser | No resend prompt, still Try 2 of 2 | Still Try 2 of 2, Attempted 1, so the refresh did not spend a try. The "Incorrect, try again." message was no longer shown. |
| 4 | Stop and restart the server, reload | Still Try 2 of 2 | Still Try 2 of 2, Attempted 1. No feedback message shown. |
| 5 | Submit `54` | Correct answer revealed, problem finished, Correct 0 / Attempted 1 | Matched |

A separate run (`55` then `56`) produced a stored ending of `second-try success`. The store file recorded try 1 as answer 55, incorrect, and try 2 as answer 56, correct.

## Finding
**Confirmed.** My M4 state boundary held up in Flask. After a server restart between the first and second attempt, the page still showed Try 2 of 2, because `JsonFileStore` wrote the attempts to a file. The M5.3 starter kept its state in a module-level dictionary in `data_store.py`, which exists only while the Python process is alive, so the same restart would have reset it.

**Exposed.** Flask showed me something my text menu never had to handle. After I answered `55` and refreshed the page, it still said Try 2 of 2 and Attempted 1, so the refresh did not spend my second try. But the `Incorrect, try again.` message disappeared, and the same happened after I restarted the server. The try number and counts survive because they are stored, but the feedback is only shown once, right after the answer is submitted. A learner who reloads sees a Try 2 screen with no hint about what happened on Try 1.

**Reconsidered.** The M5.3 constraint was to change the retry message where the outcome is decided. My M4 `Outcome` returns only a status (`retry`, `reveal`, `correct`), not wording, so the message text now lives in `app.py`. The decision to allow a retry or reveal the answer is still in `logic.py`, but the words aren't. That is a weak implementation choice to revisit if a second interface needs the same wording.

**Unresolved.** When a problem is finished, the app has no way to start another one. The page is fixed to problem `P1`, and the only reset is deleting the store file. That depends on what a saved practice session includes (Q-01), which is the territory of US-04 and US-08, so I didn't build it.

## Next action
Decide where feedback wording belongs, in the logic or the interface, before adding a second interface. Then resolve Q-01 before building resume or multi-problem practice.

Decide whether the last feedback should be stored with the attempt, so a reload can still show what happened on the previous try.