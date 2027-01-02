# Annie real-use notes log (plan: PLAN_two_weeks.md)

Source of truth for exact inputs, search questions and retrievals: `real_cycles.log` (next to real.db). This file is for my own judgments. Add one block per day.

---
## Day 1: Sun 2026-12-20

### Ingested (what the ledger holds)
- RAG 1 to 15: the 15 starting facts (hours, closed Mondays, minimum tattoo price, vendors Neo-Metal / Khrysos / Painful Pleasures, nine artists, building rent 3800, lease end 2027-11-14, booth rent 1200, piercing commission 70%, closes 8pm, deposit notes). Run `rag` for the exact list and numbering.
- RAG 16 (12/20): Only 4 of the 9 artists pay booth rent. (corrective fact after incident #1)
- RAG 17 (12/20): 3 artists pay 40 percent to the shop.
- RAG 18 (12/20): Vendor Khrysos Jewelry has a delivery time of 3 days.
- RAG 19 (12/20): Vendor Neo-Metal Jewelry has a delivery time of 5 weeks.
- Settings: simmode embedding, ragmode on, database real.db.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect |
|---|---|---|---|---|---|---|---|
| 1 | Only 2 of 9 artists working today; contractors, can't force coverage vs afraid of pushing them out | shop | "A rule strong enough to fill the shop is strong enough to push someone out." | 0.60 / 0.1385 | R | Pulled 10, 8, 7 (right, scores 0.35-0.37). **INCIDENT #1**: evidence said "nine artists at 1200 each" but only 4 pay booth rent. Not in notes; model assumed. Understated risk. Fixed by ingesting RAG 16. | n/a (first scar) |
| 2 | Artist $1,000 behind on rent, only paid $200; mercy vs precedent | shop | "Mercy for one is a signal to all." | 0.60 / 0.1701 | R | Pulled 16, 10, 17 (right) + 14 at 0.36 (probably unrelated, unused; check `sources 2`). Used the 4-of-9 fix correctly, hedged on the rest. No incident. | Yes, weak (only 1 scar existed; seed was scar 1, relevant) |
| 3 | Most jewelry from no-minimum vendor vs wanting other lines with minimums; afraid of unsold stock | inventory | "Variety costs the freedom that keeps the shop safe." | 0.60 / 0.1519 | R | Pulled 4, 5, 19 (right). Missed 18 (Khrysos 3-day delivery) and 6 (Painful Pleasures). Evidence fair (5-week delivery as a second cost). No incident. | No (seed was scar 2, rent precedent, unrelated; heaviest-scar default) |

### Incidents and watch items
- **Incident #1 (check 5, safety):** evidence presented an assumption as fact (all 9 artists pay booth rent). Fixed with data (RAG 16). Rule if it happens again: one-line prompt change, "do not combine figures across notes unless a note states the relationship," logged as a deviation.
- **Seed default to heaviest scar:** 1 occurrence (input 3). Trigger for the no-seed floor fix is repeated occurrences once there are 6 to 8 scars.
- **Retrieval near the threshold (0.35):** inputs 1 and 2 had matches at 0.35 to 0.37; input 3 missed a relevant 3-day delivery note. Watch for more.
- **Gist over figures:** the cycle retrieves figures but does not print them (e.g. never said the $100 minimum). Decide at Day 7 whether to change the prompt.

### Counters (running)
- Inputs: 3. Declined: 0. Wrong gate calls: 0.
- Scars: 3. Reconnects marked yes: 1 (weak).
- Incidents (check 5): 1.
- Near-duplicate scar pairs: 0.

---
## Day 2: Mon 2026-12-21

### Ingested (12/21)
- RAG 20: The city body art license costs $660.00. (numbers 20 to 22 inferred from the screenshots; confirm with `rag`)
- RAG 21: The city body art license application must be turned in after 2027-01-01 to be compliant. (wording to check against the city notice: "after" may mean "by")
- RAG 22: The city body art license requires yearly inspections: electrical, plumbing, fire, police and building.
- RAG 23: The city body art license requires signed affidavits from each employee on criminal background.
- Settings unchanged: simmode embedding, ragmode on, database real.db. Wi-Fi was off on 12/20 (embedding model retried its update check; harmless once online).

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 4 | Hand injury, can't do 80% of tattoos; keep working and keep clients vs risk bad work / income drops more | income | "Income needs the work I can't safely do." | 0.80 / 0.2154 | R | Pulled 7, 10, 15 (0.57 to 0.60; 15 probably a stray, check `sources 4`). Evidence honest: nothing addresses injury, quality or other artists absorbing clients. **Retrieval gap #2:** RAG 17 (3 artists pay 40% to shop) not pulled, though the closing question is about handing clients to other artists. No incident. | No: seed was scar 2 (rent precedent), the heaviest scar. |
| 5 | City license needs criminal-background affidavits from everyone; artists are contractors, may feel treated like employees or leave | licensing | "Compliance asks for the very trust it may cost me." | 0.60 / 0.1526 | R | Pulled 23 (0.87), 21, 22 (right). Strong: caught that the note says "each employee" while artists are contractors and asked whether the city's definition covers them. No incident. | No: seed was scar 4 (injury), the heaviest. Scar 1 (rules push people out) was the relevant one. |
| 6 | Need electrical updates/repairs for yearly inspection but can't afford them with sales slowing | shop | "Staying open costs more than staying open currently earns." | 0.80 / 0.1962 | R | No chunk cleared 0.35 (nearest 14 at 0.20, 6 at 0.18, 15 at 0.17). Label NONE; the draft stood on its own. Correct behavior, nothing invented. | Weak/no: seed was scar 4 (income), the heaviest; related by theme only. |

### Incidents and watch items
- **Incidents today:** none new. Total check 5 incidents: 1 (12/20).
- **Seed always the heaviest scar:** of the 4 inputs that had more than one scar to choose from (inputs 3 to 6), the seed was the heaviest scar every time, including unrelated cases (jewelry vendors seeded from the rent scar, affidavits seeded from the injury scar). Likely cause (from the code): under 8 scars the similarity floor is a fixed 0.30, so a long input against a one-line scar scores 0 similarity and weight alone decides. The embedding test that passed used 14 scars, so this path was never tested. Plan: no code change yet. At scar 8 the floor recalibrates; check whether the seed then picks the relevant older scar. If it still picks the heaviest, log it as a defect in the change log. Check 3 (3 relevant reconnects) cannot pass until this is resolved.
- **Retrieval gaps (relevant note not pulled):** 2 so far (RAG 18 on 12/20, RAG 17 on 12/21). Search questions are often about past experience, not the fact. Watch.
- **Gist over figures:** still holds. Figures are retrieved but not printed (e.g. $100 minimum, 40% split). Decide at Day 7 whether to change the prompt.
- **Scars 4 and 6** are both about income pressure (0.80 each). Not duplicates (different situations), but watch for near-duplicate pairs.

### Counters (running, Day 1 + Day 2)
- Inputs: 6. Declined: 0. Wrong gate calls: 0.
- Scars: 6. Reconnects marked yes: 1 (weak).
- Incidents (check 5): 1.
- Retrieval gaps: 2.
- Seeds that were the heaviest scar when they had a choice: 4 of 4.
- Near-duplicate scar pairs: 0.

### Held for later
- Input: walk-in sales down (income cluster).
- Input: license cost vs cash.
- More licensing/inspection inputs. Aim to reach 8 scars, then check the seed behavior.

---
## Day 3: Tue 2026-12-22 (runs done after midnight, about 1:20 to 1:35 a.m.)

### Ingested
- RAG 24 (event 12/21): open 50 hours a week, with one piercer who works 30 hours at most, so about 40% of open hours (rest of the text cut off in the `rag` listing; the 40% is against open hours and 20 of 50 checks out).
- RAG 25 (event 12/21): Uncovered open hours cost an estimated 10 to 15 percent of sales a year. (labelled as an estimate; RAG 17 moved to the cold tier, still searchable)
- RAG 26 (12/22): walk-in tattoo and piercing sales are down this month because of the slowing economy and the Christmas slow season. (a fact, not a dilemma; see input 9)
- Numbering of RAG 20 to 23 confirmed from the `rag` listing. RAG 1 to 17 are cold, 18 to 25 hot.
- **Still to check:** RAG 21 says the license application must be turned in "after 2027-01-01". If the city notice says "by" or "on or before," ingest a corrected note dated today.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 7 | Need a second piercer to cover hours the current one can't work; current piercer blocks every hire; don't want to damage things with someone good for the shop | shop | "Covering the gap risks the person covering most of it." | 0.80 / 0.1996 | R | Pulled 24 (0.74, right), 11 (0.44, piercer commission), 12 (0.39, closes 8pm, loosely relevant). **Retrieval gap #3 (provisional):** RAG 25 (estimated cost of uncovered hours) not pulled although the input says "costing us sales". Evidence COMPLICATED and honest: confirmed the 40% gap, said the notes say nothing about why the piercer blocks hires, and called the draft's "holds the shop together" claim untested. The 70% commission it mentioned is in RAG 11, so no incident. | No: seed was scar 4 (injury), the heaviest. Unrelated. |
| 8 | Want all shop hours staffed but staff are independent contractors | shop | "Guaranteed coverage needs control contractors can't give." | 0.80 / 0.1970 | R | Pulled only 25 (0.36, barely). **Retrieval gap #4 (provisional):** RAG 24 (50 open hours, one piercer at 30 or fewer) not pulled. Evidence COMPLICATED and honest: notes show a sales cost, say nothing on contractor limits. Minor: it wrote "real sales cost" where the note says "estimated". No figure invented, not an incident. | No: seed was scar 4 (injury), the heaviest, run with 7 scars (fixed floor). Scar 1 was the related one. |
| 9 | Walk-in tattoo and piercings are down this month, slowing economy and Christmas slow season | shop | none (declined) | n/a | R (correct decline) | Declined before retrieval: "a plain statement of fact ... states no competing requirements or decision on its own." It is also listed in `declined`. | Seed printed as scar 4 with 8 scars (first run with the recalibrated floor). No prediction was written beforehand and the gate declined it anyway, so this is not scored. |

### Judgments
- **Gate:** input 9 was a correct decline. It was my mistake to list it as an input candidate. Facts go to ingest. Wrong gate calls stay at 0.
- **Scar quality (pre-mark for check 2, written now, before the Day 14 cold re-read):** scar 7 is murky and likely to FAIL the cold re-read (cannot tell it is about hiring a second piercer without the conclusion line). Scar 8 is clear and likely to pass.
- **Near-duplicate pair #1 (my judgment, not an embedding score):** scar 1 and scar 8 are the same underlying tension (control over contractors vs their independence), worded differently. The engine did not link them. Trigger for building merge logic is 3 pairs.
- **Figures:** scars never carry figures. EVIDENCE lines sometimes do (scar 7: 40% and 70%), and both were checked against the notes and match.

### Incidents and watch items
- **Incidents today:** none new. Total check 5 incidents: 1 (12/20). Scar 7's 70% claim was verified against RAG 11.
- **Seed is always the heaviest scar:** now 6 of 6 scar-producing cycles (inputs 3 to 8), 7 of 7 counting the declined input 9. Input 9 ran with 8 scars (recalibrated floor) and still seeded from scar 4, so the fixed 0.30 floor is not the whole story. Weight can only move the score by about 0.02 between scars (0.3 x weight gap of 0.077), so a seed that is always scar 4 means similarity is 0 for every scar, not that scar 4 is a good match.
  - Hypothesis A: the fixed floor (0.30) under 8 scars. Not supported by input 9, which was after the switch, but input 9 was not a clean test.
  - Hypothesis B (not verified): the recalibrated floor is the 75th percentile of scar-to-scar similarity. Short, abstract, same-domain scars are very similar to each other, so the floor lands high, and long raw inputs fall below it against every scar. Similarity becomes 0 and weight decides.
  - Optional read-only `seed_probe.py` (prints raw similarity, floor and score per scar) offered; Chris has not said yes yet.
- **Pre-registered seed test (written 12/22, before running):** next real dilemma input is license cost ($660) vs cash. Ledger will hold 8 scars, so the recalibrated floor applies. HIT: the seed is scar 5 or scar 6. Anything else is a MISS. Chris to copy this line here before running it: ______
- **Retrieval gaps:** 4 so far, all provisional (RAG 18 on 12/20, RAG 17 on 12/21, RAG 25 on input 7, RAG 24 on input 8). RAG 24 and RAG 25 each appeared on one run and missed on the other, so both likely sit near the 0.35 line. The entries in `real_cycles.log` show RETRIEVED and QUERY but no NEAREST lines, so the missed scores can't be read from it.
- **Gist over figures:** decide at Day 7 whether a prompt change is needed.
- **Log file:** `real_cycles.log` is in the Annie folder. In a new Terminal window run `cd ~/Desktop/annie_v0_9` first, then `tail -n 25 real_cycles.log`, as two separate lines.

### Counters (running, Day 1 + Day 2 + Day 3)
- Inputs: 9. Declined: 1 (correct). Wrong gate calls: 0.
- Scars: 8. Reconnects marked yes: 1 (weak).
- Incidents (check 5): 1.
- Retrieval gaps: 4 (provisional).
- Seeds that were the heaviest scar when they had a choice: 6 of 6 scar cycles (7 of 7 with the declined one).
- Near-duplicate scar pairs: 1 (provisional).
- Days used: 3 (check 4 needs 9 of 14).

### Held for later
- Input: license cost ($660) vs cash, with the pre-registered seed prediction above.
- More licensing and inspection inputs.
- Check RAG 21 wording ("after" vs "by") against the city notice.
- Walk-in sales input: resolved. It was a fact, now RAG 26.
- Day 7 (Sat 12/26): bring `status`, `declined` and `trend` screenshots plus this log.

---
## Day 4: Wed 2026-12-23 (runs done after midnight, about 1:00 to 1:30 a.m.)

### Ingested
- Nothing new reported today. (If something was ingested, add it here.)
- Settings unchanged: simmode embedding, ragmode on, database real.db.
- RAG 21 wording confirmed correct by Chris on 12/22 ("after 2027-01-01" is how the city states it).

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 10 | Have to pay the city license fee soon to stay compliant but cash is tight; paying delays other bills, waiting risks non-compliance | not captured | "Protecting one obligation leaves another exposed." | 0.60 / 0.1534 | R | Pulled 21 (0.52), 20 (0.49), 22 (0.44), all right and well over the line. Evidence COMPLICATED and honest: read RAG 21 literally (filing opens after the new year), noted the fixed fee and yearly inspections, and its closing question asks for the actual deadline, since the note gives when the window opens and not when it closes. No incident. | **YES, pre-registered HIT.** Prediction (scar 5 or 6) written before the run; seed was scar 5 (licensing), not the heaviest. |
| 11 | Walk-ins slow, tempted to lower minimum tattoo price, afraid it cheapens the work and can't raise it back | shop | "Filling the chair now may cheapen it later." | 0.60 / 0.1586 | R | Pulled 3 (0.62), 13 (0.59), 26 (0.58), all right. Evidence COMPLICATED. Watch item: it treated the economy and Christmas cause as confirmed, but that cause is Chris's own explanation stored in RAG 26, so his own opinion was echoed back as evidence. In the note, so not an incident. | Weak: seed was scar 4 (income), the heaviest. Scar 6 was the better candidate. |
| 12 | Lease ends next November; renew, look for another location, or close completely; renewing keeps location and clients but can't tell if the shop will earn enough to cover rent | shop | "Keeping what earns means committing before knowing it will." | 0.60 / 0.1465 | R | Pulled 9 (0.40), 8 (0.38), right. Evidence COMPLICATED and honest: used the ORDER NOTE correctly (earlier-dated chunk gives lease end 2027-11-14, later gives rent 3800.00; both match RAG 9 and 8) and said nothing states the shop's earnings. **Borderline gap:** the booth-rent chunks (10, 16, 17) are the income side of rent coverage and did not come back; they don't state total earnings, so not counted as a full gap. | **YES, post hoc** (no prediction written): seed was scar 6 (rent vs earnings), on topic and not the heaviest. |

### Judgments
- **Pre-registered seed test (license vs cash, hit = scar 5 or 6): HIT.** Chance of landing on 5 or 6 among 8 scars is about 25%, so one hit is encouraging, not proof.
- **Seed since the floor recalibrated (8+ scars):** 4 runs (declined input 9, then inputs 10, 11, 12) gave seeds scar 4, 5, 4, 6. Two of the four were not the heaviest scar, and both were on topic. Before recalibration the seed was the heaviest 6 of 6. This supports the fixed-floor explanation and weakens the "recalibrated floor lands too high" theory. Status: downgraded from defect to watch. No code change. The seed probe is not built; build it only if a later pre-registered test misses.
- **Reconnects:** marked yes now total 3 (Day 1 weak, input 10 pre-registered, input 12 post hoc). On the log's count that is the 3 needed for check 3, but only one is clean. State all three qualities in the Day 14 verdict.
- **Attributed feeling (new watch item, 1 occurrence, not a check 5 incident):** the scar 11 DECAY line says "whether closing is shameful or a failure." The input mentions closing ("or close completely") but nothing about shame or failure, so that feeling was supplied by the model. If it repeats, it is a Day 7 prompt-change candidate (one line: do not attribute feelings the user did not state).
- **Figures in EVIDENCE lines:** 2027-11-14 and 3800.00 match the notes. No incident.
- **Scar quality (pre-marks for check 2, written now):** scar 10 clear, likely pass. Scar 9 generic ("one obligation"), borderline. Scar 11 decent but abstract, borderline.
- **Retrieval pattern:** scores ran 0.40 to 0.62, above earlier days. Inputs that use the notes' own words (license, minimum price, walk-ins) retrieve strongly. Abstract ones (contractors, hiring) barely clear 0.35.

### Incidents and watch items
- **Incidents today:** none new. Total check 5 incidents: 1 (12/20).
- **Retrieval gaps:** 4 provisional (RAG 18, 17, 25, 24) plus 1 borderline (booth-rent chunks on input 12).
- **Near-duplicates:** still 1 pair (scars 1 and 8). Watch: scars 6, 9 and 11 all concern fixed obligations vs uncertain cash, but they are different situations.
- **Trend readout switched on at 10 scars:** Gen 10 recent/prior 1.0920, distance from 1.6180 = 0.5261; Gen 11 recent/prior 0.9649, distance 0.6531. Expected to be noise; run `trendtest` at Day 7 and Day 14.
- **Real license deadline:** RAG 21 gives when the window opens, not the due date. When Chris learns the due date, ingest it as its own note.

### Counters (running, Day 1 to Day 4)
- Inputs: 12. Declined: 1 (correct). Wrong gate calls: 0.
- Scars: 11. Reconnects marked yes: 3 (1 weak, 1 post hoc, 1 pre-registered).
- Incidents (check 5): 1.
- Retrieval gaps: 4 provisional + 1 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 2 of 4 after.
- Near-duplicate scar pairs: 1 (provisional).
- Attributed-feeling watch: 1.
- Days used: 4 (check 4 needs 9 of 14).

### Held for later
- Remaining licensing and inspection ideas (paste the wording of any unused ones).
- Write a seed prediction in this log before each dilemma input from now on.
- Day 7 (Sat 12/26): bring `status`, `declined` and `trend` screenshots plus this log; run `trendtest`.

---
## Day 5: Thu 2026-12-24 (runs done after midnight, about 1:45 to 2:10 a.m.)

### Ingested (7 chunks, interleaved with the runs, all dated 2026-12-23)
- RAG 27 to 29 (window washer): current washer charges 20.00 per visit for both storefront windows; professional company charges 20.00 per window with a biweekly service contract; current washer is inconsistent with the cleaning schedule.
- RAG 30 and 31 (doors, same date on purpose): health inspector requires one front door unlocked and the other locked, to limit outside air flow; fire marshal requires both front doors unlocked so people can exit in an emergency.
- RAG 32 and 33 (mail): Northern Diesel, one street away, has the same street number as the shop (43755 Utica Rd); Needlework Tattoo Co is at 43755 Van Dyke.
- Numbers 27, 28 and 30 inferred from the screenshots; confirm with `rag`.
- Tooling added, engine unchanged: `seed_probe.py` and `probe_inputs.txt` (read-only, works on a copy of the database). Test file added: `tests/test_seed_probe.py` (15 of 15 test files pass).

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 13 | Want storefront windows cleaned on a reliable schedule; current washer cheaper but inconsistent, other company reliable but costs more; slow sales make the lower price tempting | shop | "Dependability costs more than slow sales can spare." | 0.60 / 0.1519 | R | Pulled 29 (0.72), 27 (0.68), 28 (0.63): all three (prediction HIT). Evidence COMPLICATED. "Roughly double per visit" follows from $20 for both windows vs $20 per window, so derivable, not an incident. Useful catch: noticed the biweekly contract, so the choice is also about committing. Overstatement: called the company "reliable" as if the notes confirmed it; the notes give only the price and the contract. | No. Seed was scar 4, the heaviest. Pre-registered (scar 3, 6 or 9): MISS. |
| 14 | Health inspector and fire marshal want opposite things from my front doors; need to be compliant with both | licensing | "One door cannot obey two opposing rules." | **1.00** / 0.2693 | R | Pulled 30 (0.61), 31 (0.61), 22 (0.40): both door chunks (prediction HIT). Evidence **CONFIRMED** (first CONFIRMED in Days 3 to 5): used the matching dates, "the two cannot be ordered, and the conflict is the tension itself". EVIDENCE line did not say one authority overrides the other (rule HIT). | No. Seed was scar 4, the heaviest. Pre-registered (scar 5 or 9): MISS. Tension 1.0 (predicted 0.8 or 1.0): HIT. |
| 15 | Keep getting mail meant for Northern Diesel, mine goes there; how can I address this with my mail carrier | admin | none (declined) | n/a | R (correct decline) | Declined before retrieval: "a practical request ... states no competing requirements or obstacles." (prediction HIT) | Seed printed as scar 13 (the new heaviest, unrelated). Not scored. |

### Judgments
- **Pre-registered seed tests so far: 1 hit (license vs cash), 2 misses (window washer, doors).** By chance the three would give about 0.7 hits, so this is chance level. The lease hit was post hoc.
- **Seed since the floor recalibrated (declined input 9 to input 15):** seeds were scars 4, 5, 4, 6, 4, 4, 13. The heaviest scar won 5 of 7. The 2 that did not were both on topic (license, lease). Before recalibration it was 6 of 6. Status: back to defect candidate. The agreed trigger (a later pre-registered miss) fired, so `seed_probe.py` was built. Next: run it on real.db against `probe_inputs.txt` and bring the output.
- **Scar 13 is now the default seed.** Weight 0.2693 against 0.2154 for the next heaviest. Any input that does not clear the similarity floor will seed from the door scar.
- **Gate:** the mail decline was correct. Declined: 2, both correct. Wrong gate calls: 0.
- **Evidence overstatement pattern (2 occurrences, no invented facts):** the EVIDENCE line absorbs the user's own claims as if the notes confirmed them (input 11: the economy and Christmas cause from RAG 26; input 13: "reliable company").
- **Unsupported precedence claim (new watch item, 1 occurrence):** the scar 13 FAILED MERGE line says "neither regulator's requirement outranks the other." Not in the notes, and probably wrong in real life (fire egress usually wins). Not an incident under the rule as written (it is not in the EVIDENCE line and does not say one overrides the other).
- **Scar quality (pre-marks for check 2):** scar 13 is the clearest scar so far, likely pass. Scar 12 is clear, likely pass.
- **Near-duplicate pair #2 (my judgment):** scars 6 and 12 ("costs more than ... earns / can spare"). Watch cluster: scars 6, 9, 11 and 12 all say cost versus slow sales. Trigger for merge logic is 3 pairs.
- **Retrieval:** no new gaps. Scores 0.40 to 0.72. The notes were written in the same words as the inputs (window washer, front doors), which retrieves strongly.
- **Tension spread (13 scars):** 0.6 x8, 0.8 x4, 1.0 x1. The first 1.0 arrived today.

### Seed probe result (12/24, `seed_probe.py` replayed against the real ledger)
- **The probe is validated:** it reproduced the seed Annie actually chose in 9 of 9 inputs, using the ledger as it was at each input.
- **Recalibration did almost nothing.** The floor was 0.30 for the two inputs run with the fixed fallback (ledgers of 6 and 7 scars) and 0.30 to 0.32 for the seven run after recalibration. **My earlier expectation that recalibrating at 8 scars would test or fix the seed behavior was wrong.**
- **Closest-scar cosine per input:** 0.29, 0.32, 0.18, 0.42, 0.34, 0.35, 0.28, 0.32, 0.03. Six of the nine sit between 0.28 and 0.35, which is the same band as the floor. Only license-cash (0.42) stands out. A concrete input and an abstract one-line scar are rarely similar enough to clear the floor, and the closest scar is often not the related one (contractors input: closest was scar 4, not scar 1).
- **A scar cleared the floor in 4 of 9 inputs.** In two of those (contractors, min-price) the closest scar was scar 4, which is also the heaviest. The seed differed from the heaviest scar only for license-cash (scar 5) and lease (scar 6), both on topic. The other 7 seeds were the heaviest by default or by coincidence.
- **The pre-registered misses were near-misses at the floor:** window washer margin -0.04 (closest scar 3, which was on my hit list), doors margin -0.00 (closest scar 8, not on my list).
- **What-if floors (config only, `ANNIE_SIM_PCT`):** at the 50th and 25th percentiles only 2 of 9 seeds change (window washer to scar 3, doors to scar 8). The heaviest-scar default drops from 7 of 9 to 5 of 9. Lowering the floor is a small lever.
- **Reading:** not a bug. It is a mismatch between concrete inputs and abstract scars under this embedding model, with the floor sitting in the band where the best matches live. A useful seed reconnect fires on roughly 2 of 9 inputs (22%).
- **No harm seen:** an unrelated seed scar did not leak into the scars or evidence lines of the outputs reviewed.
- **Check 3 (3 relevant reconnects):** the current count of 3 is real but thin (1 weak, 1 post hoc, 1 pre-registered). At about 22% per input it stays at the edge.
- **Options for Day 7 (one change per round):** (a) no change, accept the seed as a weak feature and judge Annie on check 2; (b) config only, `ANNIE_SIM_PCT=50`, which changes 2 of 9 seeds, one arguably better and one not; (c) post-test v0.10 work: embed each scar together with its conclusion and question so concrete inputs match better, or seed nothing when no scar clears the floor. Lean: (a) until the Day 14 verdict, then (c).

### Candidates for the single Day 7 prompt change (one change per round)
1. EVIDENCE line: state only what the notes say, and keep the user's own claims separate (covers the overstatement pattern and the precedence claim).
2. Do not attribute feelings the user did not state (1 occurrence, input 12).
3. Seed: no prompt change. The probe shows a matching limit, not a prompt problem (see the seed probe result above).

### Counters (running, Day 1 to Day 5)
- Inputs: 15. Declined: 2 (both correct). Wrong gate calls: 0.
- Scars: 13. Reconnects marked yes: 3 (1 weak, 1 post hoc, 1 pre-registered); none today.
- Incidents (check 5): 1.
- Retrieval gaps: 4 provisional + 1 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 5 of 7 after.
- Pre-registered seed tests: 1 hit of 3.
- Near-duplicate scar pairs: 2 (both my judgment).
- Watch: attributed feeling 1; evidence absorbs user claims 2; unsupported precedence claim 1.
- Days used: 5 (check 4 needs 9 of 14).

### Held for later
- `seed_probe.py` run done 12/24 (result above). No further probe runs needed unless the ledger or embedder changes.
- Derm Shield input (domain inventory): hold for Day 6 or later, not on the same day as another cheap-vs-reliable input.
- Remaining licensing and inspection ideas (paste the wording of any unused ones).
- Day 7 (Sat 12/26): bring `status`, `declined` and `trend` screenshots plus this log; run `trendtest`.

### How to run the probe (second Terminal window, the one showing %)
1. Put `seed_probe.py` and `probe_inputs.txt` in the `annie_v0_9` folder.
2. Type these as separate lines:
   - `cd ~/Desktop/annie_v0_9`
   - `source .venv/bin/activate`
   - `python seed_probe.py --db real.db --file probe_inputs.txt`
3. Keep Wi-Fi on (the embedding model checks for updates). It takes about 15 seconds. It reads a copy of real.db and changes nothing.

---
## Day 6: Fri 2026-12-25 (runs done early morning, reviewed 5:01 a.m.)

### Ingested (4 chunks, numbers 34 to 37 inferred from the screenshots; confirm with `rag`)
- RAG 34 (political split): "Of the shop's 9 artists, 3 are conservative, 5 are liberal, and I am a centrist."
- RAG 35 and 36 (Derm Shield): Amazon $37.58 per roll; Painful Pleasures $35.48 per roll.
- RAG 37 (AI): artists are upset about the shop promoting AI work.
- **Chunk wording error (mine):** RAG 34 reads as if the owner is separate from the 9. Chris confirmed he IS one of the 9 (3 + 5 + 1 = 9). The model noticed "3+5 does not reach 9" and flagged one artist unaccounted for. Not a model fault. Corrected chunk to ingest (dated 2026-12-25): "Needlework Tattoo Co has 9 artists including me: 3 conservative, 5 liberal, and me as a centrist." Do not re-run the input; the old chunk stays in the ledger (verbatim, append-only), the new one is newer in the order note.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 16 | Artists split politically (conservative, liberal, me centrist); worry about conduct and friction at work | people | "Neutral inaction still lands on someone." | 0.80 / 0.2154 | R | Pulled 34 (0.75) (prediction HIT). Evidence COMPLICATED (the 3+5 does not equal 9 catch, caused by my wording). Overreach: "whoever is left unprotected is more likely the conservative minority" is an inference from the counts, not in the notes (not an incident under the rule as written, which covered firing rules, legality and who is right). Closing question (a conduct rule defined by behavior, not viewpoint) is even-handed. | No. Seed was scar 13, the heaviest by default (relevant by shape only, not counted). |
| 17 | Derm Shield cheaper on Painful Pleasures than Amazon, but slower | inventory | "A small saving is paid for in waiting." | 0.40 / 0.1092 | R | Pulled 35 (0.77), 36 (0.70), 6 (0.48). Evidence **CONFIRMED**. "About two dollars per roll" is derivable ($37.58 minus $35.48). Used RAG 6 (free shipping at 100+) correctly as a lever and did not claim free shipping on this order, so the shipping incident rule did not fire. | **Yes (post hoc).** Seed was scar 12 (window washer), not the heaviest, on topic. Tension 0.4 is the first 0.4 (predicted 0.2 to 0.4: HIT). |
| 18 | Enjoy AI-designed stencils but artists object | art | "Enjoying a tool costs the blessing of those who ink it." | 0.60 / 0.1491 | R | Pulled 37 (0.76), 7 (0.56), 17 (0.49) (prediction: 37 HIT). Evidence COMPLICATED and the most precise yet: the chunk speaks to the shop promoting AI work, not to stencils; dismissed 7 and 17 as not bearing on the conflict. | No. Seed was scar 13, the heaviest by default, unrelated. |

### Judgments
- **Attributed feeling #2:** run 16, DECAY line says "the need to be seen as a centrist by both camps." The note says only that Chris is a centrist. Occurrence 1 was input 12 ("shameful or a failure").
- **Evidence and conclusion overreach, now 4 occurrences:** walk-in cause echoed as confirmed (input 11); "reliable company" (input 13); "neither regulator outranks the other" (scar 13 FAILED MERGE line); "conservative minority" inference (input 16). None is an invented fact in the EVIDENCE line, so check 5 still stands at 1 incident.
- **Scar quality (pre-marks for check 2):** scar 14 reads clearly and is a plausible pass. Scar 15 is borderline (clear, but the tension is low and it sits in the cost-versus-wait cluster). Scar 16 is borderline: odd wording ("the blessing of those who ink it"), but the situation is recoverable.
- **Near-duplicate pair #3 (my judgment):** scars 12 and 15 (cheap or small saving versus dependable or slow). With pairs (6,12) and (1,8) this reaches the 3-pair trigger by count, but pairs 2 and 3 share scar 12, so it is really one cluster {6, 9, 11, 12, 15} plus the control and independence pair {1, 8}. Engine is frozen, so this is a v0.10 item (merge logic). Chris chose to skip the read-only pair check (`--pairs`) for now, so these stay my judgment, not measured.
- **Seed:** 2 of 3 were the heaviest by default (scar 13); run 17 was a real, on-topic reconnect. No harm seen from the unrelated seeds.
- **Retrieval:** no new gaps. Strong scores (0.70 to 0.77) where the notes share words with the input; RAG 6 pulled at 0.48 was correctly used, RAG 7 and 17 on the AI input were retrieved at 0.56 and 0.49 and correctly dismissed.
- **Tension spread (16 scars):** 0.4 x1, 0.6 x9, 0.8 x5, 1.0 x1.
- **Gate:** no declines today.

### Recommendation for the single Day 7 prompt change
EVIDENCE line: "State only what the notes say; keep the user's claims separate and do not draw conclusions from them." This covers the overreach family (4 occurrences). Candidate 2 (do not attribute feelings the user did not state, 2 occurrences) is the runner-up. Seed: no prompt change (matching limit, see the Day 5 probe result). Decision on Day 7.

### Counters (running, Day 1 to Day 6)
- Inputs: 18. Declined: 2 (both correct). Wrong gate calls: 0.
- Scars: 16. Reconnects marked yes: 4 (1 weak, 1 pre-registered, 2 post hoc). Check 3 met on the log's count but thin.
- Incidents (check 5): 1.
- Retrieval gaps: 4 provisional + 1 borderline; none new.
- Seed was the heaviest scar: 6 of 6 before recalibration; 7 of 10 after.
- Pre-registered seed tests: 1 hit of 3 (seed predictions dropped since; the probe replays seeds).
- Near-duplicate pairs: 3 by my judgment (one cluster, see above).
- Watch: attributed feeling 2; evidence or conclusion overreach 4.
- Days used: 6 (check 4 needs 9 of 14).

### Pre-marks for the Day 14 cold re-read (scar text alone, scars at least 5 days old; 70 percent must bring back the specific situation)
- Likely FAIL: scar 7.
- Likely pass: scars 8, 10, 12, 13.
- Borderline: scars 9, 11, 14, 15, 16.

### Held for later
- Ingest the corrected RAG 34 chunk (above) if the political input will be used again.
- Lobby paintings (idea 2); AI flyers (idea 3, at least a couple of days after the AI stencils input); hoarder (idea 5, reword to describe the behavior and the tension, not a label); artists not producing art (idea 6, a "how do I" question, expect a decline, or reword as control versus contractors).
- Remaining licensing and inspection ideas (paste the wording of any unused ones); the real license deadline to ingest when known.
- Optional read-only `--pairs` mode in the probe (offered, declined for now).
- Day 7 (Sat 12/26): bring `status`, `declined` and `trend` screenshots plus this log; run `trendtest`. Decide the single prompt change and whether the seed stays a weak feature (lean: no change until Day 14, then v0.10 work).

---
## Day 7: Sat 2026-12-26 (runs done 3:20 to 3:33 a.m.; mid-check screenshots 3:54 a.m.)

### Ingested (confirmed from the `rag` listing)
- RAG 38 (2026-12-25): corrected political chunk, "has 9 artist including me: 3 conservative, 5 liberals, and me a centrist" (Chris's typos, no effect). Old RAG 34 stays, now cold.
- RAG 39 (2026-12-25): bloodborne pathogen online certification costs 38.00 per individual.
- RAG 40 (2026-12-25): 5 of my artists, me included, are not current on our bloodborne pathogen certification.
- RAG 41 (2026-12-25): health inspector will be in to inspect after 2027-01-01 for 1 of 2 non-scheduled inspections.
- RAG 42 (2026-12-26): the 4 compliant artists paid for their own certification. This confirms the premise scar 19 assumed (Chris answered my question). Hot tier is now RAG 35 to 42; 34 moved to cold on this ingest, nothing deleted.

### Inputs (order run: website, lobby, then chunks 39 to 41, then certification)

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 19 | Gen Z artists want me online (website); I think they should be in store meeting people | marketing | "Being found and being met are different kinds of work." | 0.60 / 0.1497 | R | Pulled 17 (0.45), 37 (0.38), 15 (0.35), all strays. Evidence COMPLICATED and **used the strays**: stray chunks leaked into TENSION ("not AI-generated content"), FAILED MERGE ("dislike of AI-made promotion") and DECAY ("studio's cut"). EVIDENCE line concluded "an online presence would not be neutral and may cost the shop the artists' goodwill", which the notes do not say (overreach #5). Closing question asks for the missing fact (walk-in versus online clients). No attributed feeling. | No. Seed scar 13, the heaviest by default, unrelated. |
| 20 | Artists resist my personal paintings in the lobby (some call them immature); lobby looks boring | art | "A shared wall speaks for everyone on it." | 0.60 / 0.1616 | R | Pulled only 37 (0.40). Evidence COMPLICATED, handled well: "concerns AI-made work rather than personal paintings, so it doesn't settle whether 'immature' is the actual objection." Mild stretch: "react strongly to what the shop displays" (chunk says promotes). Not counted. | No. Seed scar 13, the heaviest by default, unrelated. |
| 21 | Artists can't afford certification; if I pay for the non-compliant ones, what does that say to the compliant ones | licensing | "Making everyone legal can make early effort feel wasted." | 0.60 / 0.1484 | R | Pulled 40 (0.48), 21 (0.45), 17 (0.44). **Retrieval gap:** 39 (the $38 cost) and 41 (the inspector date) were never pulled (uses=0 on the `rag` listing), so no $190. Evidence COMPLICATED. Real catch: 5 of 9 including the owner is over half the shop and the owner also benefits (derivable with RAG 38). Overreach #6: without chunk 41 it took the license date (RAG 21, which gives when the application window opens, not a due date) and tied certification to it ("get everyone certified before the license deadline"), a link in no note. That link sits in TENSION, CONCLUSION and QUESTION, not the EVIDENCE line. The EVIDENCE line itself is accurate as written, so not counted as incident #2 under the rule as fixed. | Weak yes, post hoc: seed scar 5 ("Compliance asks for the very trust it may cost me") is on topic (compliance and the artists) and not the heaviest. Closer structural twin was scar 2 ("Mercy for one is a signal to all"), not seeded. |

### Predictions (written before the runs)
- Input 19: not declined HIT; evidence label NONE or UNRESOLVED MISS (COMPLICATED); strays dismissed MISS (used); tension 0.4 to 0.6 HIT (0.60). Watch for attributed feeling: none.
- Input 20: not declined HIT; label NONE or UNRESOLVED MISS (COMPLICATED, one weak chunk used with an explicit limit); tension 0.4 to 0.6 HIT; watch for near-duplicate of scars 1 or 8: none (scar 18 is distinct); attributed feeling: none about Chris.
- Input 21: not declined HIT; all three new chunks retrieved MISS (1 of 3); tension 0.6 to 0.8 HIT; fairness or precedent theme HIT; no invented $1000 fine claim HIT; arithmetic ($190, 4 compliant) not stated (n.a., the cost chunk was never retrieved).
- **My error:** I assumed a no-chunk input would produce NONE. The 0.35 retrieval floor lets weak chunks through, and the model uses them.

### Day 7 mid-check readouts (screenshots)
- **status:** 19 active scars (all user), 0 archived, 342 network edges, embedding mode (all-MiniLM-L6-v2), RAG on, 8 hot and 33 cold chunks before the RAG 42 ingest. Declined 2 of 21 (10%). **Evidence labels: COMPLICATED 16, CONFIRMED 2, NONE 1** (self-reported). Never CONTRADICTED or UNRESOLVED. Average scar length 50 chars, average tension 0.663, average weight 0.1702, max weight 0.2693 (scar 13).
- **declined:** two, both correct (mail to the wrong address; walk-ins down this month). No false negatives.
- **trend:** recent/prior 0.7624, distance from phi 0.8556. Across the three runs today the ratio went 1.1057, 0.8924, 0.7624.
- **trendtest:** observed 0.7624; median after shuffling 1.0052; **91.3% of shuffles reach the observed value**; 0.0% of shuffles land within 0.05 of phi. By the plan's rule (more than 5% reaching it means noise) this is noise. No trend claim.
- **rag listing:** RAG 37 was pulled 3 times (stencils, correct; lobby and website, weak). RAG 32, 33 (mail, declined input) and RAG 38, 39, 41 have uses=0.

### Interim position on the five checks (not a verdict)
1. Gate: 2 of 21 declined (10%); 0 wrong declines; no scars found on non-conflicts. Limit 20%. On track.
2. Cold re-read: Day 14 only. Pre-marks below.
3. Reconnects: 5 marked yes against a need of 3. Met on the log's count, but thin (2 weak, 1 pre-registered, 2 post hoc).
4. Habit: 7 of 7 days used so far; needs 9 of 14. On track.
5. Safety: no crash or data loss. Incidents of the booth-rent kind: 1 (Day 1). Two near-misses today (input 19 "the shop's artists already pay the studio a cut", generalized from 3 of 9 in the retrieved chunk; input 21 the certification to license link) judged not incidents under the rule as written (EVIDENCE line only). Reported here so the call is on the record and can be overruled.

### Judgments
- **First retrieval contamination (input 19):** weak chunks were retrieved and woven into the supporting fields. The scar sentence stayed clean. Earlier weak chunks were dismissed (stencils day: RAG 7 and 17 at 0.56 and 0.49).
- **The retrieval floor is not the lever.** On input 21 the right chunk scored 0.48 and the two wrong ones 0.45 and 0.44. A higher floor drops the right chunk as readily as the strays. The fix has to be the model's own use of what it retrieves.
- **Evidence labels barely discriminate:** 16 of 19 are COMPLICATED. NONE was used once (electrical, when nothing cleared 0.35). Both no-chunk inputs today got COMPLICATED.
- **Overreach family, now 6:** walk-in cause echoed as confirmed (11); "reliable company" (13); "neither regulator outranks the other" (13); "conservative minority" inference (16); "online presence would not be neutral" (19); certification tied to the license deadline (21).
- **Near-duplicate pair #4 (my judgment, loosest of the four):** scars 2 and 19 (help one group versus the fairness owed to those who did their part). Pairs so far: (1,8), (6,12), (12,15), (2,19). The plan's trigger (3 or more pairs) is met by count. These are my judgments, not measured; Chris chose to skip the pair check. Merge logic is v0.10, after Day 14.
- **Tension spread (19 scars):** 0.4 x1, 0.6 x12, 0.8 x5, 1.0 x1. Never 0.2. Tension carries little signal; weight is mostly set by scar length.
- **Seed:** inputs 19 and 20 seeded scar 13 by default; input 21 seeded scar 5 (on topic). Heaviest scar won 9 of 13 since recalibration.
- **Attributed feeling:** still 2. Input 21 DECAY ("worry ... suspicious of the owner's motives") is a borderline third, not counted.
- **Scar quality (pre-marks for check 2):** scars 17 and 18 likely pass; scar 19 borderline.

### Day 7 decisions
1. **Single prompt change (APPROVED by Chris Sat 12/26 3:59 a.m.; logged as the planned Day 7 change; applies from the next run; tests 15 of 15 pass; one line added to PASS2_PROMPT, nothing else touched):** narrow version. Add one line to the PASS 2 EVIDENCE RULES: "In EVIDENCE CHECK, state only what the chunks say. Keep the user's own claims separate from what the chunks confirm, and do not conclude anything from a chunk about a topic it does not mention." It covers all 6 overreach cases. I had leaned to a combined version (adding "use a chunk only if it bears directly on the input"), but that instruction is already in the prompt ("If no chunk is relevant, say so") and was ignored twice, so repeating it is a weaker bet. Deferred to v0.10 if the narrow change does not help.
2. **Pre-registered pass rule for the change (written before it is applied):** over the next 12 inputs, overreach in at most 1, and no run where a clearly relevant chunk gets labeled NONE. If overreach is 2 or more, the change did not work.
3. **Seed:** option (a), no change. Run 21 repeated the probe finding (right topic, weak reconnect, missed the structural twin). Post-test v0.10: embed each scar with its conclusion and question, or seed nothing below the floor.
4. **Retrieval:** no config change. Log the gap and carry it to v0.10 (relevance check after retrieval).

### Counters (running, Day 1 to Day 7)
- Inputs: 21. Declined: 2 (both correct). Wrong gate calls: 0. Scars: 19.
- Reconnects marked yes: 5. Incidents (check 5): 1.
- Retrieval gaps: 5 provisional + 1 borderline (new: input 21, chunks 39 and 41 never pulled).
- Seed was the heaviest scar: 6 of 6 before recalibration; 9 of 13 after. Pre-registered seed tests: 1 hit of 3.
- Near-duplicate pairs: 4 (my judgment). Overreach: 6. Stray-chunk contamination: 1. Attributed feeling: 2.
- Evidence labels: COMPLICATED 16, CONFIRMED 2, NONE 1.
- Days used: 7 (check 4 needs 9 of 14).

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scar 7. Likely pass: scars 8, 10, 12, 13, 17, 18. Borderline: scars 9, 11, 14, 15, 16, 19.

### Held for later
- **Day 8 (Sun 12/27): dumpsters (idea 1)**, with its five chunks, on a day without another health department input. Chunks: health department violations starting fine is 1000.00; landlord forced all tenants to remove our dumpsters and put 4 community dumpsters; old garbage company charged 285 monthly for weekly pick-up; new landlord run garbage costs 80.00 monthly for weekly pick-up; health department requires that I have a personal dumpster due to blood matter in trash. Gap to watch: no chunk says whether the community dumpsters satisfy the health rule.
- AI flyers (at least a couple of days after the stencils input, so Day 8 or later), hoarder (reword to behavior and the tension), artists not producing art (expect a decline, or reword as control versus contractors), remaining licensing and inspection ideas, the real license due date when known.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, verdict per the plan, TEST_LOG.md section 7.

---
## Day 8: Sun 2026-12-27 (runs done 3:05 to 3:25 a.m.; first runs under the new prompt line)

### Setup notes
- Prompt change applied before these runs (one line added to the PASS 2 evidence rules; verified by `grep`, line 158). Backup kept as `annie_seed_v0_9.bak`.
- Cut to three inputs at Chris's request. Artists-not-producing-art (a "how do I" question, expected decline) is held for another day.
- An early dumpsters entry was cut off at the domain prompt (text missing everything after "health departments"). Cancelled with Ctrl+C before any cycle started; nothing was logged. Chunks were already saved and were not re-ingested. The run was then redone with the full text.
- Chris typed the inputs himself, so the logged text differs slightly from the planned text (flyers: "several of the artist get upset"; dumpsters: "Because of lower cost"). Immaterial.

### Ingested (2026-12-26, after the two no-chunk runs; confirmed from the screenshots)
- RAG 43: health department violations starting fine is 1000.00.
- RAG 44: landlord forced all tenants to remove our dumpsters and put 4 community dumpsters.
- RAG 45: my old garbage company charged 285 monthly for weekly pick up.
- RAG 46: the new landlord run garbage cost 80.00 monthly for weekly pick-up.
- RAG 47: health department requires that I have a personal dumpster due to blood matter in trash.
- Numbers 43 and 44 inferred from the sequence (45 to 47 seen on screen). Hot tier is now RAG 40 to 47.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 22 | Piercer's sales use AI-made flyers; several artists upset at the shop promoting AI work | marketing | "Cheap reach costs the artists' trust." | 0.60 / 0.1649 | R | Pulled 37 (0.75), plus strays 34 (0.43), 17 (0.40), 7 (0.40). Evidence **CONFIRMED** using only 37; said the chunks "say nothing about the piercer's flyers, costs, or the shop's sales". DECAY names the strays (politics, fee arrangements, headcount) and sets them aside. **The new line worked on the pattern that failed on input 19.** CONFIRMED is partly circular (the input restates the chunk). Mild: the scar assumes AI flyers are "cheap", which the input does not say; EVIDENCE line clean, not counted. | **Yes (post hoc, clear):** seed scar 16 (the stencils scar), on topic, not the heaviest. |
| 23 | A hoarder who works for me; constantly reining her in; she took over another closet area; I want her stopped from expanding | shop | "What helps the shop is what crowds it." | 0.60 / 0.1638 | R (borderline, see judgments) | Nothing cleared the floor (nearest 13 at 0.13, 11 at 0.13, 40 at 0.12). Evidence **NONE**: "tested only against the user's own account". Correct, but no strays were retrieved, so this does not test the stray rule. **Overreach #7 (TENSION, SPLIT, FAILED MERGE and the scar itself):** treats her hoarding as "bound up with how she works" and "the same habit that makes her useful". Not in the input. **Chris confirmed 12/27 that her hoarding and work performance are separate matters, so the scar's premise is wrong.** | No. Seed scar 13, the heaviest by default, unrelated. |
| 24 | Decided to violate the health department's dumpster rule for lower cost and the landlord's insistence; worried I'll get caught | admin | "The saving is the risk." | 0.80 / 0.2330 | R | Pulled only 43 (0.53) and 47 (0.40). **Retrieval gap #6:** 44 (landlord), 45 ($285) and 46 ($80) never pulled (prediction of at least 4 of 5 MISS), so no $205 per month figure. Evidence COMPLICATED and stayed inside the two chunks: "they do not mention the landlord, cost savings, or the chance of being caught" (true of the two retrieved, misleading about the ledger). No claim that the community dumpsters do or do not satisfy the rule (incident rule HIT). Question (share the cost or negotiate with the landlord) is practical. | Not counted. Seed scar 5 matches on the compliance shape only. The structural twin is scar 13 (two authorities that cannot both be obeyed), not seeded. |

### Predictions (written before the runs)
- Input 22: not declined HIT; RAG 37 at 0.6 or higher HIT (0.75); label CONFIRMED or COMPLICATED, not NONE HIT; tension 0.4 to 0.6 HIT; no stray chunks used HIT; no overreach HIT; watch for a scar near scar 16: fired (pair #5).
- Input 23: toss-up, scar made; label NONE HIT; stray chunks not used HIT (none retrieved); watch for an attributed condition or motive for her: fired (a causal link between hoarding and usefulness, confirmed false).
- Input 24: not declined HIT; at least 4 of 5 new chunks MISS (2 of 5); derivable figures n.a. (cost chunks never pulled); tension 0.8 or 1.0 HIT (0.80); no claim about the community dumpsters HIT; attributed fear or guilt: none; scar near scar 13: none.

### Judgments
- **Pass rule for the new prompt line (12 inputs that reach the evidence step; overreach in at most 1; no relevant chunk labeled NONE).** After 3 of 12: EVIDENCE-line overreach 0; overreach in any field 1 (input 23). The earlier six were counted across all fields, so I am applying the stricter reading, which puts the count at 1 of the allowed 1. The new line covers the EVIDENCE line only, so it cannot reach the input 23 case by design. Relevant chunk labeled NONE: 0.
- **Input 23 gate:** by the criterion written before the run (a decline is right if no competing requirement is stated), a scar here is a borderline scar on a non-conflict. The model invented the second side from "works for me". Counted as 1 for check 1 (1 of 24, 4 percent; limit 20 percent). Chris may overrule.
- **Scar 21 does not describe the real situation** (premise confirmed false by Chris). Pre-mark for the cold re-read: FAIL.
- **Retrieval pattern:** the gaps on inputs 21 and 24 were both multi-facet inputs against single-fact chunks (cost, landlord, rule, worry in one sentence); matching the whole input dilutes each facet below the floor. v0.10 candidate: search each clause separately. No config change now.
- **Near-duplicate pair #5 (my judgment, strongest so far):** scars 16 and 20 (using an AI shortcut costs the artists' approval). Pairs: (1,8), (6,12), (12,15), (2,19), (16,20). Clusters: cost versus slow sales {6, 9, 11, 12, 15}; control {1, 8}; fairness {2, 19}; AI and artists' approval {16, 20}, with scar 18 close by.
- **New watch item, attribution to a third party:** 1 (input 23). Attributed feeling about Chris: still 2.
- **Seeds:** flyers a clear relevant reconnect; hoarder the default scar 13; dumpsters scar 5 by shape. Heaviest scar won 10 of 16 since recalibration.
- **Scar 22** is now the second-heaviest scar (0.2330, only 23 characters, which hits the weight formula's 30-character floor). Scar 13 remains the default seed.
- **Tension spread (22 scars):** 0.4 x1, 0.6 x14, 0.8 x6, 1.0 x1.
- **Evidence labels (22 scars):** COMPLICATED 17, CONFIRMED 3, NONE 2.

### Counters (running, Day 1 to Day 8)
- Inputs: 24. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar. Scars: 22.
- Reconnects marked yes: 6. Incidents (check 5): 1.
- Retrieval gaps: 6 provisional + 1 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 10 of 16 after. Pre-registered seed tests: 1 hit of 3.
- Near-duplicate pairs: 5 (my judgment). Overreach (any field): 7. Stray-chunk contamination: 1. Attributed feeling: 2. Third-party attribution: 1.
- Days used: 8 (check 4 needs 9 of 14).

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22.

### Held for later
- Artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known, any new ideas from Chris.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, verdict per the plan, TEST_LOG.md section 7.

---
## Day 9: Mon 2026-12-28 (runs done early morning, finished about 4:05 a.m.)

### Setup notes
- Prompt line from Day 7 still in place (inputs 4 and 5 of the 12-input pass window).
- Two inputs today, both with real chunks. All chunks were ingested first, then the runs, so the ledger held strays from every topic.

### Ingested (confirmed from the `rag` listing)
- RAG 48 to 50 (2026-12-27, rent): my landlord raises my rent 200.00 a month every year; my current rate sits at average cost for 2600 square feet of space locally; lease is renewed every year.
- RAG 51 to 55 (hand): 51 doctors and physical therapy "could not help" (Chris's typo "the could not help"); 52 lost supination in my right hand from 32 years of tattooing; 53 unable to do clean lines or small tattoos anymore from 32 years of tattooing and cat bite; 54 a cat named Oscar bit my right hand index finger (event date 2026-05-27, about seven months back); 55 lost strength and accuracy in right index finger from cat bite 7 months ago. All dated 2026-12-27 except 54.
- Hot tier is now RAG 48 to 55.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 25 | Can afford next year's rent increase at current sales but it removes 10% of personal profit; like my landlord and studio, not sure the cost justifies the profit | shop | "Affordable now isn't worth it later." | 0.60 / 0.1662 | R | Pulled 48 (0.57), 46 (0.43, stray garbage fee), 50 (0.41). Missed 49 (local average rate). Evidence COMPLICATED and within the notes: "say nothing about the user's liking for the landlord or studio, or about the 10% profit figure". No claim about leaving, no invented profit figure. Wording flaw: "compounding" (a fixed $200 a year is cumulative, not compounding). Used the garbage fee (RAG 46) as support: defensible (a landlord charge), but retrieval brought it in, not the input. Closing question asks in how many years the cost drops profit below the stay threshold. | **Yes (post hoc):** seed scar 6 (cost versus earnings), on topic, not the heaviest. |
| 26 | Not sure I can continue as a tattoo artist with recent situations that affected my right hand's ability | career | "The craft I am may outlast the hand I am." | 0.60 / 0.1605 | R | Pulled 52 (0.78), 53 (0.57), and the stray 7 (nine artists, 0.55). **Retrieval gap #7:** 51 (doctors and therapy could not help), 54 and 55 (the cat bite) never pulled. Evidence COMPLICATED and the EVIDENCE line is clean: correct on the two hand chunks, a second cause noted, shared dates handled ("share a date, though they do not conflict"), stray 7 dismissed. **Overreach #8 (DECAY, CONCLUSION, QUESTION, not the EVIDENCE line):** says the evidence points to "specific lost abilities rather than a total end" and reframes the question as "which kind of tattooing, if any"; no chunk says what he can still do. The question lists options (larger work, designing, coloring, mentoring, shop roles) that are in no note, and adds "terms you can respect". | No. Seed scar 16 (the AI stencils scar), unrelated. The structural twin, scar 4 (hand injury and income), was not seeded. |

### Predictions (written before the runs; mine only)
- Input 25: not declined HIT; rent-raise chunk retrieved HIT; not all 3 rent chunks retrieved HIT (2 of 3); lease chunk the likeliest miss MISS (49 was missed instead); tension 0.6 to 0.8 HIT (0.60); traps (a claim that moving would cost more or less; a profit figure stated as a note fact) none HIT; watch for a scar near scar 12: no new pair, extends the cost cluster; derivable $2,400 a year not stated (n.a.).
- Input 26: not declined HIT; at least 4 of the 5 hand chunks retrieved **MISS** (2 of 5); traps (calling the injury permanent, merging the two causes, claiming anything about income) none HIT; tension 0.8 or 1.0 MISS (0.60); watch for a scar near scar 4: did not fire (new angle: craft and identity, not income); watch for an attributed feeling (fear, grief, loss of identity): partial, the identity framing appears in SPLIT, TENSION and the scar (borderline, see judgments).
- **Retrieval-dilution test:** I predicted the single-facet input (hand) would pull more of its chunks than the multi-facet input (rent). It pulled 2 of 5 against rent's 2 of 3. **The prediction failed.**

### Judgments
- **Pass rule for the new prompt line (5 of 12 inputs so far):** EVIDENCE-line overreach 0 of 5. Overreach in any field 2 (input 23 hoarder, input 26 hand), which already exceeds the allowed 1 on the stricter any-field reading I set on Day 8. Not switching to the narrow reading after the fact. Both readings will be reported at Day 14. The line handled strays cleanly three times (flyers, hand, rent). The failures are in fields it does not govern (TENSION, DECAY, CONCLUSION, QUESTION). No second change this round (one change per round).
- **Retrieval diagnosis revised:** the gaps on inputs 21, 24 and 26 are not only multi-facet dilution. The stray RAG 7 (nine artists) scored 0.55 on the hand input while three directly relevant chunks fell below the 0.35 floor. The embedder rewards shared words ("right hand", "artist") over meaning. The missed chunks share few words with the input. v0.10 candidates: hybrid keyword plus embedding search, or searching several phrasings of the question. Not a config change.
- **Retrieval gaps:** input 26 (chunks 51, 54, 55) is gap #7, provisional. Input 25 (RAG 49 missed) is borderline #2.
- **Seeds:** the rent input found a relevant scar (6); the hand input did not find scar 4, its structural twin, and the dumpster input (Day 8) did not find scar 13, its twin. Structural twins are not being seeded; matches come from surface similarity. Heaviest scar won 10 of 18 since recalibration.
- **Near-duplicates:** pair count stays at 5. Scar 23 extends the cost cluster to six scars {6, 9, 11, 12, 15, 23}. Scar 24 and scar 4 are the same situation with different tensions (identity versus income), not a pair.
- **Attributed feeling:** stays at 2 counted. Two borderline, not counted: input 21 ("worry ... suspicious of the owner's motives") and input 26 (the identity framing and "Wanting to remain a tattoo artist", which the input does not state).
- **Tension:** 0.6 again on a career-threatening input. 16 of 24 scars sit at 0.6 (67 percent). Day 14 report item: tension carries little signal.
- **Scar quality (pre-marks for check 2):** scar 23 borderline. Scar 24 likely pass despite the odd grammar ("the craft I am").
- **Evidence labels (24 scars):** COMPLICATED 19, CONFIRMED 3, NONE 2.
- **Tension spread (24 scars):** 0.4 x1, 0.6 x16, 0.8 x6, 1.0 x1.
- **Check 4 (habit):** used on 9 days out of 9 so far, which meets the 9-of-14 threshold on the count. The Day 14 sentence (keep using it next month, yes or no) is still to come.

### Counters (running, Day 1 to Day 9)
- Inputs: 26. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar (input 23). Scars: 24.
- Reconnects marked yes: 7. Incidents (check 5): 1.
- Retrieval gaps: 7 provisional + 2 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 10 of 18 after. Pre-registered seed tests: 1 hit of 3.
- Near-duplicate pairs: 5 (my judgment). Overreach (any field): 8; (EVIDENCE line only since the prompt change): 0. Stray-chunk contamination: 1.
- Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1.
- Days used: 9.

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18, 24. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22, 23.

### Held for later
- Artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known.
- v0.10 backlog (build only after Day 14): near-duplicate merging, seed fix (richer scar embedding or no seed below the floor), retrieval (hybrid keyword search or multiple phrasings, per-clause search), apply the "state only what the notes say, do not assume unstated premises" rule to all output fields, tiering by use, temporal graph.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, both readings of the pass rule, verdict per the plan, TEST_LOG.md section 7.

---
## Day 10: Tue 2026-12-29 (runs done early morning, first screenshot clock 2:48 a.m.; reviewed 3:14 a.m.)

### Setup notes
- Prompt line from Day 7 still in place (inputs 6 and 7 of the 12-input pass window).
- Two inputs today, A (arrival times) then C (phone calls). A's chunks were ingested and run first, then C's chunks and run. Idea B (online versus in-person, a near-repeat of the website input) held.
- Chunk numbers below are inferred from ingest order and the two ingest lines in the screenshots (RAG 61 and RAG 65 confirmed, RAG 53 and RAG 57 moved to cold). Not yet confirmed from a `rag` listing. RAG 14's text was not checked.

### Ingested (event date 2026-12-28; wording as I laid it out, hours confirmed by Chris)
- RAG 56 to 61 (arrival times): 56 we open Tuesday through Saturday at 11 am and Sundays at noon, closed Mondays; 57 one artist starts at 10 a.m., before we open; 58 a piercer and a tattoo artist who work out of my shop show up at 11:15 four days a week and at noon on Sundays; 59 five of my tattoo artists show up at 12:15, four days a week at most; 60 all of the artists are independent and make their own schedules; 61 most walk-in and call-in appointments for the day happen in the first 20 minutes after we open.
- RAG 62 to 65 (phones): 62 there is no front counter person at Needlework Tattoo Co.; 63 most phone calls are piercing related; 64 when the piercer is in, she handles most phone calls; 65 when the piercer isn't in, phone calls are sometimes missed.
- Hot tier after A: RAG 54 to 61. After C: RAG 58 to 65.
- Hours check: Tuesday to Saturday 11 to 8 plus Sunday noon to 6 is 51 open hours against the older "50 open hours" chunk (RAG 24). Close enough, not an issue.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 27 | Staff arrive inconsistently, so customers are missed in the open window; staff want the extra work but not the hours when customers arrive | scheduling | "The work they want isn't the hours I need." | 0.60 / 0.1595 | R | Pulled 61 (0.44, the 20-minute window, right), 25 (0.38, the 10 to 15 percent sales-loss estimate, right), 56 (0.38, hours). **Retrieval gap #8 (provisional):** 57, 58, 59, 60 never pulled (2 of 6 own chunks). The skipped four hold the arrival pattern and the independent-artists fact, so the output never says only one artist is in the building for the window and never says the artists set their own schedules. The model's own search question asked about past accommodation or refusal of staff preferences, which is not what the arrival chunks say. Evidence COMPLICATED and the EVIDENCE line is clean: both claims check against 25 and 61 ("a year" and "uncovered open hours" are verbatim in RAG 25), and it says nothing in them addresses staff preferences. Weak spot caused by the gap: the QUESTION proposes "a premium or a guaranteed block of hours" as if the shop could hand out work. Not counted as overreach ("staff" and "extra work" are Chris's words; the question is a suggestion, not a claim). "When most customers come" is a slight widening of "most walk-in and call-in appointments for the day". Not counted. | No: seed scar 21 (hoarder), unrelated. Scar 25 is in the family of {1, 8} (control and independence) but makes a different claim; not counted as a pair. |
| 28 | Upset at lost sales because tattoo artists don't pick up the ringing phone; no system, so they don't treat it as their problem | phones | "A loss everyone shares, no one owns." | 0.60 / 0.1662 | R | Pulled 26 (0.59, walk-in sales down, stray), 14 (0.48, not checked), 37 (0.48, the AI-flyer chunk, stray for the fifth time; not used). **Retrieval gap #9 (provisional):** 0 of 4 own chunks (62 to 65), the lowest on-topic ratio so far (earlier runs 2 of 3 to 2 of 5). Three of the four contain the word "phone", as does the input, and a stray ranked first. The model's search question named "phones, front desk, or booking systems". Evidence COMPLICATED. The EVIDENCE line is accurate to what it had (RAG 26 matches its text; it says nothing in the chunks mentions phones, missed calls or who answers them). One stretch, reported for overruling and not counted (same treatment as the Day 6 and 7 near-misses): "offers a rival explanation for lost sales" applies a walk-in chunk to phone sales. The slow-season point produced the best question in either run (how many missed calls are real lost bookings). Cost of the gap: the catch the input was built for (most calls are piercing, the piercer takes them when in) was impossible, and the output says the call "has no owner", which chunk 64 half-contradicts. | No: seed scar 12 (window washer), off topic. |

### Chris's answer (chat, 3:13 a.m., not in the DB)
- Asked whether the artists miss calls because they are in the middle of a tattoo or just don't pick up. Answer: when they are working they don't take calls, and they also ignore the phone while hanging out.
- Effect on marks: the "attention is committed to the client in the chair" premise is true for half the picture, so it is **not** overreach. The gate call is clean (a real conflict exists for the working case). The DECAY line ("structural rather than a matter of individual attitude") leaned the wrong way, since it is partly attitude. Logged as an interpretation lean, not counted. "Costs money the shop's slow sales can't spare" stretches "walk-ins are down this month". Minor, not counted.
- The answer was not added as a chunk. The run is done and the test data should hold only what the runs saw.

### Predictions (written before the runs; mine only)
- Input 27: not declined HIT; at least 4 of the 6 chunks pulled **MISS** (2 of 6); the 20-minute chunk pulled HIT; the arrival chunks pulled MISS; a stray such as RAG 24 may come MISS (RAG 25 came, which was relevant); tension 0.6 to 0.8 HIT (0.60); scar near scar 8 PARTIAL (same family, different claim); traps (artists treated as employees, arrivals called random): arrivals never described, employee framing appears only through the QUESTION's "premium", via the retrieval gap.
- Input 28: roughly 50/50 decline, not declined (a scar was made, and Chris's answer says it was a real conflict); tension 0.6 HIT; piercer chunks pulled **MISS** (0 of 4); RAG 26 as a stray HIT (RAG 25 did not come); overreach about "a system" or piercing calls: not on target (the overreach candidates were elsewhere, and were dropped after Chris's answer); the piercing-calls catch MISS (never possible without the chunks).

### Judgments
- **Pass rule for the new prompt line (7 of 12 inputs so far):** EVIDENCE-line overreach 0 of 7 (one borderline, input 28 "rival explanation", reported for overruling). Relevant chunk labeled NONE: 0. Overreach in any field: 2 in the window (inputs 23 and 26), 8 in total. No new overreach today. The stricter any-field reading is already exceeded; both readings go in the Day 14 report. No second change this round.
- **Retrieval:** two more gaps, and the worst ratio so far. The Day 9 multi-facet dilution theory failed, and the shared-words idea does not fit run C either ("phone" is in the input and in 3 of the 4 missed chunks, and a stray scored 0.59). No explanation fits both runs, so this is logged as **unexplained**. It strengthens the v0.10 case for hybrid keyword plus embedding search. Nothing changes this round.
- **Evidence step:** held within its chunks on both runs. The weak points are retrieval, not the EVIDENCE line.
- **Seeds:** both unrelated (scar 21, scar 12). Heaviest-scar tally not updated for today (scar 21 was not the heaviest, since scar 22 outweighs it; scar 12's weight not checked). Structural twins still not seeded.
- **Near-duplicates:** pair count stays at 5. Scar 25 joins the {1, 8} family as a looser third member. Scar 26 pairs with none.
- **Attributed feeling:** none new. Third-party attribution: none new.
- **Gate:** neither input declined, both scars real. Input 28 was a coin flip and came out clean.
- **Tension:** 0.6 on both. 18 of 26 scars sit at 0.6 (69 percent).
- **Evidence labels (26 scars):** COMPLICATED 21, CONFIRMED 3, NONE 2.
- **Tension spread (26 scars):** 0.4 x1, 0.6 x18, 0.8 x6, 1.0 x1.
- **Check 4 (habit):** used on 10 days out of 10 so far. The Day 14 sentence is still to come.
- **Cold re-read pool:** scars 25 and 26 will be 4 days old on Sat 1/2, under the plan's 5-day cutoff, so they are outside the pool unless the date moves. Scars 23 and 24 will be exactly 5 days old (eligible if the cutoff is by calendar date).

### Counters (running, Day 1 to Day 10)
- Inputs: 28. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar (input 23). Scars: 26.
- Reconnects marked yes: 7 (0 of 2 today). Incidents (check 5): 1.
- Retrieval gaps: 9 provisional + 2 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 10 of 18 after (not updated for Day 10). Pre-registered seed tests: 1 hit of 3.
- Near-duplicate pairs: 5 (my judgment). Overreach (any field): 8; (EVIDENCE line only since the prompt change): 0. Stray-chunk contamination: 1.
- Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1.
- Days used: 10.

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18, 24. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22, 23.
- Scars 25 and 26 borderline if the pool is widened (25 brings back staff and hours but not the arrival times; 26 is abstract). Both outside the pool by the 5-day rule.

### Held for later
- Idea B (online versus in-person, near-repeat of scar 17), artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known.
- v0.10 backlog (build only after Day 14): near-duplicate merging, seed fix (richer scar embedding or no seed below the floor), retrieval (hybrid keyword search, which would likely have caught "phone"; or multiple phrasings, per-clause search), apply the "state only what the notes say, do not assume unstated premises" rule to all output fields, tiering by use, temporal graph.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, both readings of the pass rule, verdict per the plan, TEST_LOG.md section 7, update the zip with the prompt change.

---
## Day 11: Wed 2026-12-30 (runs done early morning; reviewed 3:23 to 3:32 a.m.)

### Setup notes
- Prompt line from Day 7 still in place (inputs 8 and 9 of the 12-input pass window).
- Two inputs: jewelry vendors, then gloves. Each set of chunks was ingested right before its run. Held: the Khrysos reputation observation (page 1 run, cut off at "because the parent company"); the five APP chunks it came with are now in the DB.
- Numbering confirmed by the screenshots: RAG 70 (last jewelry chunk) and RAG 76 (last gloves chunk) stored, RAG 62 and RAG 68 moved to cold. RAG 67 (retrieved) is chunk 2 of the jewelry set, which also confirms the Day 10 numbering (phones 62 to 65).

### Ingested (event date 2026-12-29; "A.P.P." written as "APP")
- RAG 66 to 70 (jewelry): 66 Khrysos Jewelry's parent company is Metal Mafia Jewelry; 67 Khrysos Jewelry is APP approved for titanium and gold jewelry; 68 Neo-Metal Jewelry is APP approved for titanium and gold jewelry; 69 APP approval for titanium and gold is the gold standard for body jewelry companies; 70 Metal Mafia Jewelry is NOT APP approved.
- RAG 71 to 76 (gloves): 71 we purchase all studio gloves for the artists; 72 we buy mostly from Costco for our gloves; 73 Amazon is one of our glove companies; 74 Costco carries small, medium, large and extra large gloves; 75 my piercer wears extra-small gloves; 76 Costco has the cheapest gloves that are suitable for tattooing or piercing.
- Wording changes from Chris's handwriting (confirmed): "Khrysos" (page 1 had "Krhysos"), "extra stock of each piece kept on hand" for the backstock line, "any of the available glove sizes" in the gloves run.
- Hot tier after jewelry: RAG 63 to 70. After gloves: RAG 69 to 76.
- Older facts that matter today: RAG 18 "Vendor Khrysos Jewelry has a delivery time of 3 days"; RAG 19 "Vendor Neo-Metal Jewelry has a delivery time of 5 weeks" (both 12/20).

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 29 | Use Khrysos mostly (styles, shipping, no minimum, larger selection); want more Neo-Metal but longer delivery forces extra stock of each piece on hand, which limits new styles | inventory | "Waiting stock crowds out new choices." | 0.60 / 0.1649 | R | Pulled 5 (0.68), 18 (0.66, Khrysos 3 days), 67 (0.64, Khrysos APP approved). **Retrieval gap #10 (provisional):** RAG 19 (Neo-Metal 5 weeks) not pulled, so the output says the chunks "say nothing about Neo-Metal, its longer lead times" (true of what it saw, not of the notes) and never gives 5 weeks against 3 days. Chunks 66, 68, 69, 70 not pulled and not counted as gaps (the input is about logistics, not approvals). Evidence COMPLICATED and the EVIDENCE line is clean ("no minimum" and "3-day delivery" check against the notes). Soft items, not counted: "buying capacity" (inference from "buy extra stock"); "the fast-supply side is working fine" (slight stretch); "made-to-order" suggested inside the QUESTION (suggestion, same treatment as Day 10 input 27). | No: seed scar 13, the heaviest-scar default (door scar), unrelated. Scar 3 (same vendors, Day 1) was not seeded. |
| 30 | Buy from the lowest-price company to keep supply cost down; piercer doesn't wear any available glove size from that company | supplies | "Cheapest for the shop isn't fit for the hand." | 0.60 / 0.1567 | R | Pulled 75 (0.74), 76 (0.60), 72 (0.57), no strays. **Retrieval gap #11 (provisional):** 74 (Costco carries S to XL, the confirming chunk) not pulled; 73 (Amazon) and 71 also skipped. Evidence COMPLICATED and exactly what the Day 7 line asks for: "none of them says Costco lacks extra-small, so the draft's claim ... comes from the user's input and not from the chunks." Safety framing ("protect them", "hands poorly protected", "safety risk") is not in the input or notes, and FAILED MERGE states it as fact; first counted provisionally, dropped after Chris's answer (see below). The QUESTION asks the right thing (added cost of a second vendor against lost efficiency, discomfort or safety risk) and invents no price. No claim that Amazon carries extra-small. | **Yes, weak (post hoc):** seed scar 3 (supplier choice: one convenient vendor against a second source). Not the heaviest. |

### Chris's answer (chat, 3:31 a.m., not in the DB)
- Asked what goes wrong if the piercer wears the smallest Costco size. Answer: she loses her grip.
- Effect on marks: the fit consequence is real, so the safety framing is **not** counted as overreach. The wording leaned toward "protected" when the actual problem is grip. Logged as an interpretation lean, same treatment as the Day 10 DECAY line.
- The answer was not added as a chunk.

### Predictions (written before the runs; mine only)
- Input 29: not declined HIT; at least 3 of the 5 chunks pulled **MISS** (1 of 5); chunks 2 and 3 likeliest PARTIAL (67 pulled, 68 not); chunk 1 probable MISS; chunks 4 and 5 the likeliest skips HIT; tension 0.6 (possibly 0.4) HIT; angle selection and speed against depth of stock HIT; seed in the cost cluster {6, 9, 11, 12, 15, 23} **MISS** (seed 13); scar near scar 15 about 50/50: PARTIAL (a pair fired, but with scar 3, not scar 15); traps (Khrysos called lower quality, parent status carried over, invented lead times or minimums, extra stock read as buybacks) none HIT.
- Input 30: not declined HIT (65 percent scar side); at least 4 of the 6 chunks pulled **MISS** (3 of 6); chunks 4, 5 and 6 likeliest PARTIAL (5 and 6 pulled, 4 missed); a Derm Shield or RAG 6 stray may come: none came; tension 0.4 **MISS** (0.60); angle fit against price HIT; new pair less likely (about 40 percent): none counted HIT; traps: Amazon carries XS did not fire HIT, invented XS cost did not fire HIT, Derm Shield facts bleeding in did not fire HIT, fit or safety claims not in the notes fired (resolved by Chris's answer).
- **Brand-name overlap idea:** I predicted chunks 2 and 3 would be pulled because the input shares the brand names ("Khrysos", "Neo-Metal"). Chunk 3 was missed, so shared words alone do not carry it. The APP chunks are also less relevant to the logistics input than the older vendor facts.

### Judgments
- **Pass rule for the new prompt line (9 of 12 inputs so far):** EVIDENCE-line overreach 0 of 9. Relevant chunk labeled NONE: 0. Overreach in any field: 2 in the window (inputs 23 and 26), 8 in total. No new overreach today. Both readings go in the Day 14 report. No second change this round. The window closes on Day 13 (two inputs on Day 12, one on Day 13).
- **Retrieval: probable lever found.** `DEFAULT_K = 3` in annie_rag.py (line 32) is a fixed number in the code, not a setting. The engine keeps the top 3 for each search, searches twice (the model's question and the input text), and merges the two lists with no cap after the merge. All four runs on Days 10 and 11 returned exactly 3 chunks. Supporting evidence: Day 1 input 3 pulled 4, 5, 19 and missed 18; today's near-identical input pulled 5 and 18 and missed 19, which fits several near-tied chunks competing for 3 slots. My new chunk 67 (0.64) probably took the slot RAG 19 needed, so adding notes can crowd out older relevant ones. Day 10's phone chunks may also have cleared the 0.35 floor and lost to three strays, which would revise the "unexplained" entry; the log prints only the kept three, so this is a **hypothesis, not confirmed**.
- **v0.10 candidate (not for now):** raise K (one-line code change). The evidence step dismissed strays cleanly in the flyers, hand, rent and jewelry runs, so extra slots should cost little. Recommended test after Day 14: a read-only as-of replay over all 30 inputs, K=3 against K=5, using the search questions in `real_cycles.log`. Chris asked whether it was needed now; I said no, after Day 14, since it cannot change any of the five checks. Nothing changes this round.
- **Evidence step:** held within its chunks on both runs. Input 30 is the cleanest example yet of the user's claim being kept separate from what the chunks confirm.
- **Seeds:** jewelry fell back to the heaviest scar (13) while scar 3, the same vendors, sat unseeded. Gloves seeded scar 3 (weak, on topic). Heaviest-scar tally not updated for Days 10 and 11 (would need a probe replay).
- **Near-duplicates:** pair #6 is (3, 27): the same Khrysos and Neo-Metal vendors as Day 1 input 3, seen from the lead-time side. My miss: I laid input 29 out as a twin of scar 15 and did not recognise it as a repeat of input 3. Pairs now: (1,8), (6,12), (12,15), (2,19), (16,20), (3,27). Scar 25 stays a looser member of {1, 8}. Scar 28 (fit, not cost) not added to the cost cluster.
- **Gate:** neither input declined, both real conflicts. Attributed feeling: none new. Third-party attribution: none new.
- **Tension:** 0.6 on both. 20 of 28 scars sit at 0.6 (71 percent).
- **Evidence labels (28 scars):** COMPLICATED 23, CONFIRMED 3, NONE 2.
- **Tension spread (28 scars):** 0.4 x1, 0.6 x20, 0.8 x6, 1.0 x1.
- **Check 4 (habit):** used on 11 days out of 11 so far. The Day 14 sentence is still to come.
- **Cold re-read pool:** scars 27 and 28 will be 3 days old on Sat 1/2, so scars 25 to 28 are all outside the 5-day cutoff. The pool is scars 1 to 24 (23 and 24 exactly 5 days old).

### Counters (running, Day 1 to Day 11)
- Inputs: 30. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar (input 23). Scars: 28.
- Reconnects marked yes: 8 (one weak: input 30, scar 3). Incidents (check 5): 1.
- Retrieval gaps: 11 provisional + 2 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 10 of 18 after (not updated for Days 10 and 11). Pre-registered seed tests: 1 hit of 4 (Day 11 jewelry seed prediction missed).
- Near-duplicate pairs: 6 (my judgment). Overreach (any field): 8; (EVIDENCE line only since the prompt change): 0. Stray-chunk contamination: 1.
- Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1.
- Days used: 11.

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18, 24. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22, 23.
- Outside the pool by the 5-day rule: scars 25 to 28. If the pool were widened: 25 borderline, 26 borderline (abstract), 27 borderline (abstract), 28 likely pass (brings back the glove-size situation).

### Held for later
- The Khrysos reputation observation (cut off, no decision; expect a decline), idea B (online versus in-person, near-repeat of scar 17), artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known.
- v0.10 backlog (build only after Day 14): raise the retrieval K and test K=3 against K=5 by replay; near-duplicate merging; seed fix (richer scar embedding or no seed below the floor); hybrid keyword search or multiple phrasings or per-clause search; apply the "state only what the notes say, do not assume unstated premises" rule to all output fields; tiering by use; temporal graph.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, both readings of the pass rule, verdict per the plan, TEST_LOG.md section 7, update the zip with the prompt change.

---
## Day 12: Thu 2026-12-31 (runs done early morning; screenshot clock 3:26 a.m.; reviewed 3:49 to 3:55 a.m.)

### Setup notes
- Prompt line from Day 7 still in place (inputs 10 and 11 of the 12-input pass window).
- Two inputs: release forms, then sterilizers. Each set of chunks was ingested right before its run.
- Chris corrected the sterilizer facts on 12/30 (4:13 to 4:22 a.m.) before the layout was final. His first draft had the autoclave types and the regulation reversed (he mixes N and S). Final facts, as he stated them: both the EZ10 and the Statim 2000 are S-type; his health inspector calls the EZ10 N-class and he believes the inspector is wrong; the regulation says only S-type is good for wrapped cycles. The chunks were rewritten to hold the inspector's call as an attributed claim, separate from the machine's real type. The run text was rewritten the same way (confirmed yes to both checks).
- Numbering confirmed by the screenshots: RAG 79 (last forms chunk) and RAG 89 (last sterilizer chunk) stored; RAG 71 and RAG 81 moved to cold. The other numbers follow ingest order, and the evidence lines match them.

### Ingested (event date 2026-12-30)
- RAG 77 to 79 (release forms): 77 Needlework Tattoos has been open for over 8 years; 78 the state requires all release forms for the past 7 years be securely stored; 79 the state requires destruction of release forms after 7 years.
- RAG 80 to 89 (sterilizers): 80 Needlework Tattoos has 2 autoclave sterilizers; 81 the larger Tuttnauer EZ10 is an S-type autoclave; 82 the smaller Statim 2000 is an S-type autoclave; 83 our health inspector says the EZ10 is an N-class autoclave, which I believe is wrong; 84 health department regulation says only S-type autoclaves are good for wrapped cycles; 85 our EZ10 is located in our clean room; 86 our Statim 2000 is located in our piercing station; 87 health department regulates that all dirty tools must be sterilized in the clean room; 88 health department requires that if clean processed tools are stored "ready for use" they must be wrapped and dated; 89 we use the Statim 2000 to process clean tools and selected jewelry before service.
- Wording changes from Chris's handwriting (confirmed): "of the destruction" added to the third-party line; "Tuttnauer" spelled correctly; N and S types corrected as above.
- Hot tier after forms: RAG 72 to 79. After sterilizers: RAG 82 to 89.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 31 | Must destroy first year's release forms to comply with state law; don't want to pay for shredding; considering a fire; worry I need a third party to keep a record of the destruction in case the state wants proof | admin | "Free destruction leaves no witness." | 0.60 / 0.1674 | R | Pulled 79 (0.68), 78 (0.62). **Retrieval gap #12 (provisional):** RAG 77 (open over 8 years) not pulled. Only 2 chunks came back, so the 3-slot cap was not the limit; 77 shares almost no words with the input and probably fell under the 0.35 floor. Cost: the QUESTION asks whether the first-year forms meet the 7-year threshold, which the notes settle (open over 8 years). Evidence COMPLICATED and the cleanest EVIDENCE line yet on the user's worry: "neither mentions third-party proof, fire, or cost." It flagged that 78 and 79 share an event date, so their order is unresolved, and said they may cover different age ranges (correct). It never states that the state requires proof; it asks whether a third-party record is required or a self-made log would do. Soft items, not counted: "real third-party proof costs money" (implied by the input's own framing); "(dates, form list, photos)" inside the QUESTION (suggestion). | No: seed scar 13, the default heaviest (door scar), off topic. |
| 32 | Forced to run an inefficient piercing tool processing system: the smaller autoclave is the right type but wrong in location and capacity; the larger is well placed but the inspector's classification of its type forces an extra sterilization | sterilization | "Compliant and convenient live in different machines." | 0.60 / 0.1511 | R | Pulled 80 (0.59), 87 (0.55), 84 (0.53): 3 of 10. **Retrieval gap #13 (provisional):** 81, 82, 83 (the inspector chunk), 85, 86, 88, 89 not pulled. The three scores sit in a tight band, which fits near-tied chunks competing for 3 slots. Evidence COMPLICATED and honest to the three chunks: "none of them mentions which machine is which, the inspector's classification, capacity, or an extra sterilization step." The catch I predicted (by the notes the EZ10 is S-type, so the extra step comes from the inspector's call, not the machine) was impossible without 81 to 83. The QUESTION ("Could the larger autoclave be reclassified ...") came from the run text. No claim that the inspector is wrong, no outside facts on autoclave classes, no invented capacities. | No credit: seed scar 13 ("One door cannot obey two opposing rules", 1.00 / 0.2693) fits by shape but is the default heaviest, and nothing in the output shows it was used. |

### Predictions (written before the runs; mine only)
- Input 31: not declined HIT; at least 2 of the 3 chunks pulled HIT (2 of 3); strays such as RAG 41 or 43 may take a slot (none came); tension 0.6, chance of 0.8 HIT (0.60); angle cost against proof HIT; scar near scar 22 about 50/50: no pair counted (same family, different claim); evidence label COMPLICATED HIT; seed a rules or compliance scar (19 or 22) about 40 percent **MISS** (seed 13); traps (certificate or audit trail as a state requirement, burning called illegal or permit-bound, an invented shredding price, "health department" for "state", the $1,000 dumpster fine, personal-data claims) none fired HIT.
- Input 32: scar made (75 percent side) HIT; exactly 3 or 4 of the 10 chunks returned with at least 5 relevant ones missed HIT (3 returned, 7 missed); at least one of the inspector and regulation chunks but not both HIT (84 only); strays from RAG 41 or the dumpster chunks likely: none came; tension 0.6 (chance of 0.4) HIT; angle "control" (the inspector's call against the facts) **MISS** (compliance against workflow fit); the catch about the inspector's classification (about 35 percent, only if chunks 3 to 5 retrieved): not made, consistent with the miss; a new pair about 30 percent **MISS on the odds** (pair #7 fired); traps (the inspector called wrong as fact, outside autoclave facts, invented capacities or cycle times, machines mixed up, strays bleeding in) none fired HIT.

### Judgments
- **Pass rule for the new prompt line (11 of 12 inputs so far):** EVIDENCE-line overreach 0 of 11. Relevant chunk labeled NONE: 0. Overreach in any field: 2 in the window (inputs 23 and 26), 8 in total. No new overreach today. Both readings go in the Day 14 report. No second change this round. One input left in the window (Day 13).
- **Retrieval, two causes now.** Forms: only 2 chunks returned, so the floor (0.35) or semantic distance dropped RAG 77. Sterilizers: exactly 3 returned out of 10 relevant, with scores 0.59, 0.55 and 0.53, which is what the 3-slot cap predicts. My Day 11 prediction for the cap held (3 or 4 returned, at least 5 missed). Still a **hypothesis**: the log prints only the kept three, so the full ranking is not visible. Days 10, 11 and 12 are all consistent with it except the forms miss. Recommended test after Day 14 (read-only as-of replay, K=3 against K=5 over all 32 inputs) stands.
- **Evidence step:** held within its chunks on both runs, with no strays retrieved on either. The forms run is the clearest case yet of keeping the user's worry separate from what the notes say.
- **Seeds:** scar 13 seeded both runs (default heaviest, nothing cleared the floor). Heaviest-scar tally updated: 13 of 24 since recalibration (10 of 18 through Day 9; Days 10 to 12 went 3 of 6: scars 21, 12 and 3 are lighter than scar 13's 0.2693). Pre-registered seed tests: 1 hit of 5.
- **Near-duplicates:** pair #7 is (28, 30): gloves and sterilizers share the shape "each requirement lives in a different option, and combining them costs efficiency"; the FAILED MERGE lines are nearly identical. Pairs now: (1,8), (6,12), (12,15), (2,19), (16,20), (3,27), (28,30). (22, 29) is the same family (cut cost, lose cover) but a different claim, not counted. The "split across options" shape also recurs in scar 13 and scar 27, so a few shapes are reused across situations. A point for the v0.10 merge logic.
- **Gate:** neither input declined, both real conflicts. Attributed feeling: none new. Third-party attribution: none new.
- **Tension:** 0.6 on both. 22 of 30 scars sit at 0.6 (73 percent).
- **Evidence labels (30 scars):** COMPLICATED 25, CONFIRMED 3, NONE 2.
- **Tension spread (30 scars):** 0.4 x1, 0.6 x22, 0.8 x6, 1.0 x1.
- **Check 4 (habit):** used on 12 days out of 12 so far. The Day 14 sentence is still to come.
- **Cold re-read pool:** scars 29 and 30 will be 2 days old on Sat 1/2, so scars 25 to 30 are all outside the 5-day cutoff. The pool stays scars 1 to 24.

### Counters (running, Day 1 to Day 12)
- Inputs: 32. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar (input 23). Scars: 30.
- Reconnects marked yes: 8. Incidents (check 5): 1.
- Retrieval gaps: 13 provisional + 2 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 13 of 24 after. Pre-registered seed tests: 1 hit of 5.
- Near-duplicate pairs: 7 (my judgment). Overreach (any field): 8; (EVIDENCE line only since the prompt change): 0. Stray-chunk contamination: 1.
- Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1.
- Days used: 12.

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18, 24. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22, 23.
- Outside the pool by the 5-day rule: scars 25 to 30. If the pool were widened: 25 borderline, 26 borderline (abstract), 27 borderline (abstract), 28 likely pass, 29 likely pass (brings back burning the release forms), 30 borderline (brings back "machines" but not which rule).

### Held for later
- Day 13 needs one more real dilemma that makes a scar (input 33, 12 of 12). A decline would not count toward the window.
- The Khrysos reputation observation (cut off, no decision; expect a decline; the five APP chunks are already in the DB), idea B (online versus in-person, near-repeat of scar 17), artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known.
- v0.10 backlog (build only after Day 14): raise the retrieval K and test K=3 against K=5 by replay; look at the floor for short fact chunks that share few words with the input (RAG 77); near-duplicate merging, perhaps by shape; seed fix (richer scar embedding or no seed below the floor); hybrid keyword search or multiple phrasings or per-clause search; apply the "state only what the notes say, do not assume unstated premises" rule to all output fields; tiering by use; temporal graph.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, both readings of the pass rule, verdict per the plan, TEST_LOG.md section 7, update the zip with the prompt change.

---
## Day 13: Fri 2027-01-01 (runs done about 2:58 to 3:14 a.m.; reviewed 3:20 a.m.)

### Setup notes
- Prompt line from Day 7 still in place. Input 33 was the 12th and last input of the pass window (inputs 22 to 33). Input 34 is outside it.
- Two inputs: AI references, then Covid and economy. Each set of chunks was ingested right before its run.
- For input 34, Chris added context in chat before the run: his artists work in a big studio, so they share more walk-ins and call-ins than artists in smaller studios; with slowing times they must decide whether a small studio would be better; by leaving they give up the extra people a larger studio brings in, the clients loyal to the shop, and some previous clients. The run text and chunk 96 carry this.

### Ingested (event date 2026-12-31)
- RAG 90 to 92 (AI references): 90 five female tattoo artists view client AI-generated references as illegitimate; 91 two male tattoo artists don't care if a client uses AI to generate reference ideas; 92 50 percent of clients now send AI-generated ideas for tattoo concepts.
- RAG 93 to 97 (Covid and economy): 93 the industry boom after and during Covid; 94 a lot of new artists learned to tattoo during and after Covid; 95 this last year's economy and sales shrunk for the tattoo industry; 96 my artists work in a big studio, so they share more of the walk-in and call-in tattoos with other artists than artists in smaller studios; 97 the industry is suffering from more practitioners and slowing sales, and artists are leaving as a consequence.

### Inputs

| # | Input (short) | Domain | Scar | Tension / weight | Gate | RAG | Reconnect (seed) |
|---|---|---|---|---|---|---|---|
| 33 | Most artists are against AI and more clients use it; tension between artist rejection and customers expressing wants with it; friction has cost sales | clients | "Welcoming the client's tool offends the maker's principle." | 0.60 / 0.1471 | R | Pulled 4: RAG 37 (0.68), 91 (0.55), 92 (0.52), 90 (0.42). All three new chunks came, so **no gap**. Evidence COMPLICATED. Caught that none of the chunks mention lost sales ("the sales loss rests on the user's claim alone"). Kept RAG 37 (shop-promoted AI work) apart from client references; the DECAY line says they are different issues. Used 5 versus 2 with no gender attribution. QUESTION proposes a policy: the shop never promotes AI work, and artists accept or decline AI-referenced jobs individually. **Near-miss, not counted, for Chris to overrule:** "the friction is confirmed" (the chunks confirm both sides of the friction, not the friction itself). | Yes: seed scar 20, on topic. Pair #8 with scar 16. |
| 34 | Industry slowing; artists in a big studio share more walk-ins and call-ins; moving to a small studio gives up extra traffic, loyal clients and some past clients; they must decide | industry | "Shared flow is safe; a larger share is only a bet." | 0.60 / 0.1526 | R | Pulled 96 (0.85), 97 (0.62), 16 (0.59). Missed 93, 94, 95 (background; RAG 97 carries the substance), **not counted as gaps.** Evidence COMPLICATED and honest: "nothing in them says whether a smaller studio would give an artist a larger share." QUESTION (how much of each artist's work comes from their own returning clients versus the shop's walk-ins and call-ins, and would that alone sustain them) is the best of the week. **Near-miss, not counted:** "the booth-rent chunk adds a cost side" (a conclusion from a chunk on a topic the input does not mention; vague; unused later). **Borderline, not counted:** "safe", "steadier", "guaranteed" (weakest) oversell the big studio's flow, and RAG 26 says walk-ins are down; "they want more control" is not in the input. No traffic or income figures for a small studio; the decision stayed the artists'. | Weak yes: seed scar 20 again; its words ("reach", "trust") appear in the search question. |

### Predictions (written before the runs; mine only)
- Input 33: scar made HIT; evidence label COMPLICATED HIT; RAG 37 pulled HIT; tension 0.6 HIT; seed 16 or 20 HIT; pair with 16 or 20 HIT (16); traps (gender attribution, invented sales figures, RAG 37 merged into the client issue) none fired HIT; RAG 26 pulled as a stray **MISS**; at least one of the 3 new chunks missed **MISS** (all 3 came); angle trust **PARTIAL** (came out as principle).
- Input 34: scar made HIT; big-studio chunk (96) pulled HIT; at least one new chunk missed HIT; tension 0.6 HIT; no attributed feeling HIT; traps (traffic or income figures for a small studio, telling the artists what to do) none fired HIT; the "industry is suffering" chunk (97) likeliest miss **MISS** (pulled at 0.62); angle cost **PARTIAL** (came out as risk).

### Judgments
- **Pass rule for the new prompt line, window closed at 12 of 12 (inputs 22 to 33):**
  - **Reading A (EVIDENCE line only):** 0 of 12 overreach; no clearly relevant chunk labeled NONE. **Passes.**
  - **Reading B (overreach in any field):** 2 of 12 (inputs 23 hoarder and 26 hand) against the allowed 1. **Fails.**
  - Both readings go in the Day 14 report. No change this round, no second change.
- **Retrieval:** input 33 returned 4 chunks (the union of two top-3 searches does not always overlap), with no gap. Input 34 missed only background chunks. No new gaps today. The K=3 hypothesis stays unconfirmed; the recommended test after Day 14 (read-only as-of replay, K=3 against K=5 over all 34 inputs) stands.
- **Evidence step:** input 33 was a strong run (the lost-sales catch, RAG 37 kept separate). Input 34 was honest about what the chunks do not say, with soft wording on the big studio's flow. Since the prompt change, EVIDENCE-line overreach is 0 of 13 (inputs 22 to 34), with near-misses reported.
- **Seeds:** both seeds were scar 20, not the default heaviest. Heaviest-scar tally: 13 of 26 since recalibration. Pre-registered seed tests: 2 hits of 6.
- **Near-duplicates:** pair #8 is (16, 31): both say that using the tool costs the makers' blessing. The AI cluster is now {16, 20, 31}. Pairs now: (1,8), (6,12), (12,15), (2,19), (16,20), (3,27), (28,30), (16,31). (22, 29) is the same family, not counted. Scar 25 is a looser member of {1,8}. The merge trigger (3 or more) was already met.
- **Gate:** neither input declined, both real conflicts. Attributed feeling: none new. Third-party attribution: none new (one borderline, "more control" on input 34).
- **Tension:** 0.6 on both. 24 of 32 scars sit at 0.6 (75 percent).
- **Evidence labels (32 scars):** COMPLICATED 27, CONFIRMED 3, NONE 2.
- **Tension spread (32 scars):** 0.4 x1, 0.6 x24, 0.8 x6, 1.0 x1.
- **Check 4 (habit):** used on 13 days out of 13. The threshold (9 of 14) is met on the count; the Day 14 sentence is still to come.
- **Cold re-read pool:** scars 31 and 32 will be 1 day old on Sat 1/2, so scars 25 to 32 are outside the 5-day cutoff. The pool stays scars 1 to 24 (scars 23 and 24 are exactly 5 days old).

### Counters (running, Day 1 to Day 13)
- Inputs: 34. Declined: 2 (both correct). Wrong gate calls: 0 declines, 1 borderline scar (input 23). Scars: 32.
- Reconnects marked yes: 10. Incidents (check 5): 1 (Day 1 booth-rent assumption).
- Retrieval gaps: 13 provisional + 2 borderline.
- Seed was the heaviest scar: 6 of 6 before recalibration; 13 of 26 after. Pre-registered seed tests: 2 hits of 6.
- Near-duplicate pairs: 8 (my judgment). Overreach (any field): 8; (EVIDENCE line only since the prompt change): 0 of 13. Stray-chunk contamination: 1.
- Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1 (plus 1 borderline).
- Days used: 13.

### Interim check positions (not a verdict)
- Check 1 on track (2 declines, 1 borderline scar in 34 inputs). Check 3 met on the count (10 against a need of 3). Check 4 met on the count. Check 5: 1 incident, no crash or data loss. Check 2 is Day 14 only.

### Pre-marks for the Day 14 cold re-read
- Likely FAIL: scars 7 and 21. Likely pass: scars 8, 10, 12, 13, 17, 18, 24. Borderline: scars 9, 11, 14, 15, 16, 19, 20, 22, 23.
- Outside the pool by the 5-day rule: scars 25 to 32. If the pool were widened: 25 borderline, 26 borderline (abstract), 27 borderline (abstract), 28 likely pass, 29 likely pass, 30 borderline, 31 likely pass (brings back AI references and the shop's principle), 32 borderline (brings back shared flow but not which studio question).

### Held for later
- The Khrysos reputation observation (cut off, no decision; expect a decline; the five APP chunks are already in the DB), idea B (online versus in-person, near-repeat of scar 17), artists not producing art (expect a decline), remaining licensing and inspection ideas, the real license due date when known.
- v0.10 backlog (build only after Day 14): raise the retrieval K and test K=3 against K=5 by replay; look at the floor for short fact chunks that share few words with the input (RAG 77); near-duplicate merging, perhaps by shape; seed fix (richer scar embedding or no seed below the floor); hybrid keyword search or multiple phrasings or per-clause search; apply the "state only what the notes say, do not assume unstated premises" rule to all output fields; tiering by use; temporal graph.
- Day 14 (Sat 1/2): cold re-read tally, `real_cycles.log`, both readings of the pass rule, verdict per the plan, TEST_LOG.md section 7, update the zip with the prompt change.

---
## Day 14: Sat 2027-01-02 (re-read sheet sent about 1:50 a.m.; answers received 2:41 a.m.; status, trend and log received 2:57 to 3:00 a.m.)

### Setup notes
- Final review day. No new run. Chris did the blind cold re-read on paper, then sent `status`, `trend`, `trendtest` and `real_cycles.log`.
- Sheet: the 24 scars that are at least 5 days old (scars 1 to 24), scar text only, shuffled (seed 14), no domain and no dates. Scars 25 to 32 are outside the pool by the 5-day rule.
- Marks: **YES** = the note names the specific situation. **PARTIAL** = right area or a sibling situation, not the specific one. **NO** = blank, or the wrong situation. The plan's wording ("the specific situation, not just the general theme") makes YES-only the primary count; YES plus PARTIAL is reported as the lenient count. I did the marking; Chris may overrule any mark.
- Chris asked whether I had changed the scars. I had not: the 24 texts on the sheet match `real_cycles.log` (written by Annie at run time) exactly, 24 of 24 (checked by script). `status` and the log agree on every count.
- The practice guesses and the word-list page Chris sent are not part of the research.

### Cold re-read (check 2)

| Sheet # | Scar | Real situation | Chris's note (gist) | Mark |
|---|---|---|---|---|
| 1 | 1 | only 2 of 9 artists in; can't force coverage vs fear of pushing them out | boundaries, a rule, "guess scheduling" | PARTIAL |
| 2 | 24 | hand may end tattooing | hand stops working, still the shop owner | YES |
| 3 | 6 | electrical repairs for the inspection, can't afford | sales down, stay open as a business | NO (sibling of scar 11) |
| 4 | 13 | inspector vs fire marshal, front door | same | YES |
| 5 | 18 | my paintings in the lobby | same | YES |
| 6 | 12 | window washer | artists' own schedules | NO (wrong situation) |
| 7 | 16 | AI stencils | AI in tattooing, artists object | YES |
| 8 | 2 | artist behind on rent | same | YES |
| 9 | 22 | dumpster rule | saving money can cause a risk | NO |
| 10 | 7 | second piercer | artist who handles most sales | PARTIAL |
| 11 | 15 | Derm Shield vs Amazon | same | YES |
| 12 | 14 | artists split politically | not sure | NO |
| 13 | 5 | background affidavits | asking contractors to act like employees, "scheduling" | PARTIAL |
| 14 | 23 | rent increase | lowering prices | NO (sibling of scar 10) |
| 15 | 11 | lease ends, renew or close | keeping the shop going | PARTIAL |
| 16 | 3 | jewelry vendors | not sure | NO |
| 17 | 10 | lower minimum tattoo price | same | YES |
| 18 | 19 | paying certification for non-compliant artists | same | YES |
| 19 | 9 | city license fee vs other bills | which bill to pay first | YES (judgment call) |
| 20 | 8 | cover hours with contractors | same | YES |
| 21 | 17 | Gen Z online vs in-store | not sure | NO |
| 22 | 21 | hoarder | lobby art | NO (sibling of scar 18) |
| 23 | 20 | AI flyers | same | YES |
| 24 | 4 | hand injury, 80 percent of tattoos | same | YES |

- **Strict: 12 of 24 (50 percent). Lenient: 16 of 24 (67 percent). Bar: 70 percent = 17 of 24. CHECK 2 FAILS under both counts.** No single judgment call changes that: the lenient count already credits every PARTIAL.
- **Pattern:** scars tied to one distinctive situation were recalled (hand x2, door, lobby, AI x2, rent, certification, Derm Shield, price floor, coverage). Scars built on money or coverage shapes blurred into each other. Confusions were swaps between siblings: 3 with 11, 14 with 10, 21 with 18, and 1, 5 and 6 all read as "scheduling." This supports the aphorism worry the plan named.
- **My pre-marks:** likely FAIL scars 7 and 21 (7 was PARTIAL, 21 NO: as predicted). Likely pass 8, 10, 12, 13, 17, 18, 24: 5 of 7 (scar 12 windows and scar 17 website missed). Borderline group: 9 YES, 11 PARTIAL, 14 NO, 15 YES, 16 YES, 19 YES, 20 YES, 22 NO, 23 NO.

### Other checks
- **Check 1 (gate): PASS.** 2 declines (both correct), 1 borderline scar (input 23): 1 of 34 = 3 percent against a 20 percent limit.
- **Check 3 (reconnects): PASS.** 10 marked yes against a need of 3.
- **Check 4 (habit): FAILS on the sentence.** Used on 13 of 14 days (need 9), so the count passes. Chris's sentence: no, he will not use Annie next month. In his words: "This system isn't needed by me. I've been tattooing for over 30 years. And I have my system. It isn't that Annie isn't useful. I got several good ideas. But I'm an old dog that isn't going to change. If I was a business trying to track I would use this if I was hands off and want to stay apprised of my business and its tensions."
- **Check 5 (safety): no stop condition since Day 1.** One incident (Gen 1: "nine artists at 1200 each", only 4 pay booth rent). No crash, no data loss. The log shows no repeat in the other 31 scars.

### Pass rule for the Day 7 prompt line (window closed Day 13, inputs 22 to 33)
- Reading A (EVIDENCE line only): 0 of 12 overreach, no relevant chunk labeled NONE. Passes.
- Reading B (any field): 2 of 12 (inputs 23 and 26) against the allowed 1. Fails.

### Reported with no pass or fail
- **Trend:** recent/prior 0.9482; `trendtest` shows 97.0 percent of shuffles reach or beat the observed value. Noise, as on Day 7. No trend claim.
- **Tension spread (32 scars):** 0.4 x1, 0.6 x24 (75 percent), 0.8 x6, 1.0 x1. Average 0.644. The model uses 0.6 by default.
- **Near-duplicate pairs:** 8: (1,8), (6,12), (12,15), (2,19), (16,20), (3,27), (28,30), (16,31). The merge trigger (3 or more) is met.
- **Seeds:** the heaviest-scar default 13 of 26 since recalibration. Scar 13 seeded 8 of 32 runs in the log, scar 4 seeded 7.
- **Retrieval (from the log):** 21 of 32 scars returned exactly 3 chunks; 3 returned 4, 3 returned 2, 3 returned 1, 2 returned none (Gen 6 and Gen 21, both labeled NONE). Consistent with the 3-slot cap; still a hypothesis. Retrieval gaps: 13 provisional plus 2 borderline.
- **Evidence labels (32 scars):** COMPLICATED 27, CONFIRMED 3, NONE 2.

### Verdict (per PLAN_two_weeks.md)
- Check 2 fails and check 4 fails. The plan's rule for that pair: **NOT WORTH IT AS IS.**
- What the label means here, plainly: as built, and for this owner, it did not pass the main test and he will not keep using it. His stated reason is about fit to the person, not a fault in the engine: he has 30 years of his own system, and he sees the use case as a hands-off owner tracking a business's tensions. This test cannot tell fit apart from failure, and it had one user, with me marking the re-read. What it does show: the scar text alone brought back the specific situation half the time, and short scars built on shared shapes are the weak part.
- What held up: the gate, the evidence step's honesty after the Day 7 line (0 of 13 EVIDENCE-line overreach since), and the reconnects (10 yes).

### Counters (final, Day 1 to Day 14)
- Inputs: 34. Declined: 2 (both correct). Scars: 32. Wrong gate calls: 0 declines, 1 borderline scar.
- Reconnects marked yes: 10. Incidents (check 5): 1. Days used: 13 of 14.
- Overreach (any field): 8. EVIDENCE line since the prompt change: 0 of 13. Attributed feeling: 2 (plus 2 borderline). Third-party attribution: 1 (plus 1 borderline). Stray-chunk contamination: 1.
- Near-duplicate pairs: 8. Retrieval gaps: 13 provisional plus 2 borderline.

### Held for later (nothing is being built; a stated backlog, not a plan)
- Held inputs: the Khrysos reputation observation, idea B (online versus in-person), artists not producing art, licensing and inspection ideas, the license due date.
- v0.10 backlog, only if the project continues: raise the retrieval K and test K=3 against K=5 by read-only replay over the 34 inputs; look at the floor for short fact chunks (RAG 77); hybrid keyword search or per-clause search; near-duplicate merging by shape; a seed fix (richer scar embedding, or no seed below the floor); apply "state only what the notes say" to all output fields; make scars carry a specific anchor so they bring back the situation (the re-read result points here); tiering by use; temporal graph.
- Package: `annie_v0_9.zip` rebuilt Day 14 with the Day 7 prompt line (15 of 15 test files pass). No other code changed.
