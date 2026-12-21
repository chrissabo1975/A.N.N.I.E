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
## Day 3: (copy the Day 2 block)
