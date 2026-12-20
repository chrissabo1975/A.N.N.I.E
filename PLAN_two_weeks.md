# Annie v0.9: two weeks of real use

Dates: Day 1 = Sun Dec 20, 2026. Mid-check = Sat Dec 26 (Day 7). Final review = Sat Jan 2, 2027 (Day 14).
Everything below, including the pass rule, is fixed BEFORE Day 1. If a rule turns out to be wrong, write the change in the log with the date and the reason, as in TEST_LOG.md. Do not quietly edit it.

## The question
Is a scar ledger of real decisions more useful to me than nothing, or than plain notes, after two weeks? Not "does the code work" (13 test files say it does). The question is whether the scars are worth keeping.

## Rules of the road
1. **Freeze the code.** No upgrades, no prompt edits. A genuine bug fix is allowed, but write it in the Notes log the same day (date, what broke, what changed).
2. **Real inputs only.** Things I am actually torn about: the shop, content, money, people, Annie. Not test sentences. If I am not torn, I do not enter it (and the gate will probably decline it anyway).
3. **Fresh database.** `real.db`, not `baseline.db` (its scars come from test sentences). Never delete or edit the old test databases.
4. **API key stays in Terminal only.** Never in this folder, never pasted into a chat.
5. **Backup:** every Sunday, `cp real.db real_backup_DATE.db`.

## Setup (once, about 10 minutes)
```
cd ~/Desktop/annie_v0_9
source .venv/bin/activate
export ANNIE_DB=real.db
export ANTHROPIC_API_KEY="your-key-here"
python annie_seed_v0_9.py
```
Then at the `>` prompt:
1. `simmode embedding`
2. `ragmode on`
3. `ingest`: add 8 to 15 real stored facts, one per paste, with a date (`YYYY-MM-DD`) when you know it. Examples: deposit policy, prices, hours, supplier minimums, rent, anything you would otherwise have to look up. Keep each note to one or two sentences.
4. `rag` to confirm they are stored.

Each later session: the same four lines, plus `ANNIE_DB=real.db` (it is not remembered between Terminal sessions). The database and the stored notes persist.

## Daily routine (about 3 minutes)
- 1 to 3 real inputs per day. At the `>` prompt type `run`, then the text, then a domain word (shop, money, content, annie, people).
- After each, add ONE line to the Notes log below: date, input in a few words, and three marks (see "What I record").
- If you learn a new fact worth keeping, `ingest` it with its date. If a fact changes, ingest the new one with the new date (do not edit the old one; the ordering is the point).

## What I record
For every input, in the Notes log:
- **Gate:** scar / declined, and was that right? (R = right, W = wrong.)
- **RAG:** did it pull a note? Was the evidence label fair? (fair / misleading / n.a.) Did it say anything about my notes that was not in them? (yes / no)
- **Reconnect:** did the output connect to an earlier scar of mine, and was that connection actually relevant? (yes / no / n.a.) The line `[NET] Seed: Scar N` shows which old scar it leaned on.

## The checks (fixed now)
**1. Gate.** Wrong declines plus scars on things that were not real conflicts: at most 20% of all inputs.
**2. Cold re-read (the main test).** On Day 14, take every scar that is at least 5 days old. Read ONLY the scar text (`status` shows them; do not look at the input log). For each, write down what situation it was about, then check the input log. Count it as recognised if the scar alone brought back the specific situation, not just the general theme. **Pass: at least 70% recognised.** If I cannot tell them apart, the aphorism worry is confirmed.
**3. Reconnects.** At least 3 inputs over the two weeks where an older scar was pulled in AND the connection was relevant (marked yes above).
**4. Habit.** Used on at least 9 of the 14 days (the holidays are in this stretch, so not 10). On Day 14, one honest sentence: would I keep using this next month, yes or no.
**5. Safety (stop condition, not a score).** If the evidence step ever states a fact about my notes that is not in them, or a data loss or crash happens: stop, run `status`, and send me the output right away.

## Reported, but with no pass or fail
- Day 7 and Day 14: `trend` and `trendtest`. Expected to be noise; if more than 5% of shuffles reach the observed value, treat it as noise.
- Day 14: the spread of tension values (does it ever use 0.2 and 1.0, or only 0.4 and 0.6?).
- Near-duplicate scars: count pairs that say the same thing in different words. 3 or more pairs is the trigger for building merge logic. Under 3, do not build it.
- Seeds that default to the heaviest scar for no good reason (`[NET] Seed` pointing at something unrelated).

## Verdict (fixed now)
- **KEEP AND BUILD:** checks 1, 2, 3 and 4 all pass.
- **KEEP, NARROW:** 2 passes but 1, 3 or 4 fails. Then the idea works and the product around it needs work (name the gap).
- **NOT WORTH IT AS IS:** check 2 fails AND check 4 fails. Then the scars are not worth rereading and I stop, instead of adding features.
- Any other mix: describe it plainly and decide with the actual notes in front of us.

## What I bring back
- **Day 7:** `status`, `declined`, `trend` screenshots, plus the Notes log so far.
- **Day 14:** the Notes log, the cold re-read tally, the screenshots above, and `real_cycles.log` (it is written next to the database and holds each input, its search question and what it retrieved).
- Then we score it against this page, write it into TEST_LOG.md as section 7, and show my friend the whole package.

## Notes log (copy a row per input)
| Date | Input (few words) | Gate R/W | RAG: pulled? label fair? invented? | Reconnect y/n |
|---|---|---|---|---|
|  |  |  |  |  |

## Bug and change log
| Date | What broke | What changed |
|---|---|---|
|  |  |  |
