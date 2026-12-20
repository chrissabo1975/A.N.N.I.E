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
## Day 2: (copy the Day 1 block)
