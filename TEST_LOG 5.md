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
- **Second run (queries and near-miss scores now logged): same outcome.** Same four passes, same two misses, overall PASS again, so the result reproduced.
  D2: the model's search question ("Have I stayed late or made exceptions for clients before...") scored 0.17 / 0.15 against the notes, far below 0.35. U2 scored 0.28 / 0.27, near the threshold.
  **Finding:** the model writes its search question about the user's *past experience*, not about the stored *fact*. Lowering the threshold to 0.25 would rescue U2 but not D2: 0.17 is inside the background noise. The script's first hint ("try ANNIE_RAG_MIN=0.25") was wrong for D2 and has been replaced by advice that depends on how close the nearest note came.
- **Next (free, no key): `python retrieval_probe.py`.** Compares the model's six real questions with using the user's own input text as the query, and checks 8 unrelated inputs for false matches. Rule fixed before the run: adopt "also search with the input text" at the highest threshold in {0.35, 0.30, 0.25} where the union recovers both notes in at least 5 of 6 scenarios and at most 1 of 8 unrelated inputs pulls in a note. If none qualifies, change nothing.

## Not yet tested
- The RAG layer with a real model: contradiction test, ablation (`ragmode on` vs `off`).
- Whether embedding mode improves actual cycles, not just retrieval.
- Behaviour over weeks of real use.

- **Retrieval probe result (run on the Mac, free):** model question alone found both notes in 4 of 6 scenarios. Input text alone: 5 of 6 at 0.35, 6 of 6 at 0.30. Union: 5 of 6 at 0.35 with 0 of 8 unrelated leaks (qualifies); 6 of 6 at 0.30 with 0 leaks (qualifies); at 0.25, 2 of 8 leaks (does not). By the pre-set rule (highest qualifying threshold) the verdict is **adopt "also search with the input text" at 0.35**. Caveat: D2's second note scores 0.35 on the input text, exactly at the threshold, so D2 is the scenario most likely to flip. Threshold left at 0.35 (one change per round).
- **Change made (v0.9.1 candidate):** `retrieve_evidence(query, input_text)` searches with both and merges by chunk, keeping the better score. New test `test_union_search.py`; `test_followups.py` expected lookup count changed from 2 to 3 (intended). 13/13 test files pass, three runs.
- **Next:** rerun `contradiction_test.py` once (about 12 calls). Pass rule, set now: both D2 and U2 must retrieve both notes (no RETRIEVAL MISS), and the overall verdict must still PASS. If D2 alone misses, that is the 0.35 edge, and the 0.30 option (also qualifying) is the single next change.
- **Third contradiction run (with input-text search): 6 of 6 PASS.** Dated 3/3 (D1, D2, D3 COMPLICATED), undated 3/3 (U1, U2, U3 UNRESOLVED), every scenario retrieved both notes [1, 2], no other outcomes. Pre-set rule met: D2 and U2 no longer miss, overall PASS. Previously 4 of 6 on two runs. The model's own wording on U2 correctly said nothing retrieved speaks to revenue or payoff time, i.e. it did not invent support. Caveats: one run; D2 sits at the 0.35 edge (0.35 on the input text), so a second run is the cheap check that it is stable, not luck.
- **Fourth contradiction run (second with input-text search): 6 of 6 PASS again.** Both notes retrieved in all six scenarios, so D2's edge-of-threshold retrieval held. Label drift seen: D2 was COMPLICATED last run and CONTRADICTED this run, both accepted by the rule (dated scenarios pass on either when the sentence says the later note supersedes). Labels are the model's own judgment and wobble at the COMPLICATED/CONTRADICTED boundary; retrieval is the part that is now stable. Undated scenarios were UNRESOLVED both times, with no invented ordering.
- **Status:** retrieval fix confirmed on 2 runs. Next test: ablation (`ragmode on` vs `off`).
