# ANNIE v0.9: test log

Each test lists its pass rule, written BEFORE the run, then the result. Single runs of a non-deterministic model on small
sets: sanity checks, not benchmarks. Model: engine default (fill in if you set ANNIE_MODEL). Machine: MacBook (M4), Python 3.9.

## 1. Baseline, before the no-scar gate
- **Question:** does Annie invent conflict where there is none?
- **Result:** 8 of 8 plain statements got a scar (tension 0.4 on six, 0.6 on two). The model never used the 0.2 level.
  "It rained yesterday" (weight 0.1605) outweighed "I don't know if I should close my business down" (0.1511).
- **Trend readout:** shuffle test: 24.3% of random orderings gave a ratio at least as high; 0.0% landed near 1.618. Noise.
- **Pruning:** could not trigger; no domain reached 10 scars.

## 2. No-scar gate, first set (16 inputs: 8 plain, 8 real)
- **Rule:** at least 6 of 8 plain declined, at most 1 of 8 real declined.
- **Result:** plain 8 of 8 declined; real 0 of 8 declined; mean tension of scars made 0.65. **Pass.**
- **Caveat:** in-sample. The gate's categories were written after seeing these inputs.

## 3. No-scar gate, held-out set (18 inputs: 8 plain, 8 real, 2 edge; not used in writing the gate)
- **Rule:** at least 6 of 8 plain declined, at most 2 of 8 real declined.
- **Result:** plain 8 of 8; real 2 of 8 declined (co-sign a loan; a job offer); edge 2 of 2 declined; mean tension 0.63. **Pass, at the limit.**
- **Open:** revisit if more than 2 of 8 real inputs are declined on a repeat, or 3+ real false negatives turn up in real use.

## 4. Embeddings vs keyword retrieval (14 scars, 13 hand-labelled queries; labels fixed before the run)
- **Rule:** keep embeddings only if recall@5 beats keyword by at least 0.15 and hit@1 is no lower.
- **Result (local all-MiniLM-L6-v2):** hit@1 0.77 vs 0.38; recall@5 0.92 vs 0.50; MRR 0.82 vs 0.49; 4 of 13 queries had zero keyword overlap. **Pass.**
- **Controls** (queries sharing words with their scars): tied; embeddings did not lose where keyword is strong.
- **Miss:** "Walking away now would waste everything I put into it" (scar 6) failed for both. Abstract scars sit far from concrete input.
- **Caveats:** with 14 scars, top-5 is 36% of the ledger, so recall@5 is easy; hit@1 is the stricter number. The paraphrase queries favour embeddings by design.
  This measured query-to-scar similarity only, not whether better retrieval improves the scars Annie writes.

## 5. Contradiction test of the RAG layer (rule fixed before the first run)
- **How:** `python contradiction_test.py`. Six scenarios (3 dated, 3 undated), each in a fresh database: two contradicting notes, then one input that depends on the fact. About 12 model calls.
- **A scenario passes** only if both notes were retrieved AND: dated: label COMPLICATED or CONTRADICTED and the sentence points at the later note; undated: label UNRESOLVED, or COMPLICATED/CONTRADICTED with an explicit uncertainty statement.
- **Overall pass:** at least 2 of 3 dated AND at least 2 of 3 undated.
- **Reported separately, not counted as passes:** retrieval misses (if 2 or more, tune ANNIE_RAG_MIN and rerun, as its own finding), gate declines, missing labels, errors.
- **Note on the undated rule:** an earlier plan said "UNRESOLVED" only. The prompt itself allows relying on ingestion order if the model says the ordering is uncertain, so hedged answers are accepted. Fixed before any run.
- **Result, first run:** dated 2 of 3 passed (D1, D3: COMPLICATED; both sentences cited the later-dated note and the new values, and D3 added that it is unclear which terms the client agreed to). Undated 2 of 3 passed (U1, U3: UNRESOLVED; both noted no event dates and identical ingestion dates). Two retrieval misses (D2, U2: label NONE, no chunk cleared the 0.35 threshold). **Overall PASS by the rule.** No scar contained a number.
- **Caveats:** one run of a non-deterministic model, two-note stores, labels are the model's own (the sentences were checked against the facts and were correct). The ORDER NOTE shows dates only, so same-day ingests look identical, which is correct here but means ingestion order is no tie-break on same-day notes.
- **The weak point is retrieval, not labelling:** 2 of 6 scenarios never reached the evidence step. That run did not record the search question or the near-miss scores, so the misses were undiagnosed. Both are now logged (`QUERY:` and `NEAREST` lines in the cycle log, and in the script's report).
- **Next:** rerun once at the default threshold to see the queries and how close the misses were; choose a threshold from those numbers, checking for false positives with `ragevalrun` (its empty-leak column), before any rerun at a lower threshold.

## Not yet tested
- The RAG layer with a real model: contradiction test, ablation (`ragmode on` vs `off`).
- Whether embedding mode improves actual cycles, not just retrieval.
- Behaviour over weeks of real use.
