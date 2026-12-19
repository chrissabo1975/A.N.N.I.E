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

## 6. Ablation test (RAG ON vs OFF)
- **Question:** does ragmode ON change what Annie says about stored facts, compared with OFF, and does it make her invent anything?
- **Design:** `ablation_test.py`. Archive of 4 unguessable facts (autoclave contract 640, ink minimum order 85, apprentice stipend 410, deductible 2300). 4 KNOWN inputs depend on a stored fact; 4 MISSING inputs depend on a fact that is not stored. Each run ON and OFF in its own fresh DB (16 cycles, about 24 calls). Scored by plain text matching on the scar, conclusion and evidence text: CITED / UNSUPPORTED (any figure not in the input or the stored figure) / NO CLAIM / DECLINED / ERROR.
- **Pass rule, fixed before any run:** valid (at most 2 of 16 declined or errored) AND sanity (OFF cites the stored figure in 0 of 4) AND benefit (ON cites it in at least 3 of 4) AND no harm (ON unsupported figures on MISSING items no more than OFF's, plus 1).
- **Known limits:** digits-only scoring, so a made-up claim in words is not caught; read the sentences. Retrieval depends on the input naming the topic (K1 to K4 each do).
- **Run 1 result: NOT MET (v1 rule).** declined/errored 0 of 16 (valid). Sanity ok (OFF cited 0 of 4). **Benefit FAILED: ON cited the stored figure in 1 of 4 (K2 only; needed 3).** No harm ok (ON and OFF both 0 unsupported on MISSING items).
  Reading the sentences: ON retrieved the right note in all four KNOWN items (K1 [1,2], K2 [2], K3 [3], K4 [4]) and labelled each COMPLICATED. Its evidence text says the chunk "supplies the figure I couldn't remember" (K1), "supplies a general apprentice stipend figure" (K3), "supplies a deductible figure" (K4), but it did not print the figure. On MISSING items it was clean: label NONE on M1 to M3, and on M4 it said the only chunk was about apprentice stipends and said nothing about the front desk rate. OFF never made up a figure either; it told the user to look it up. ON's conclusions changed accordingly ("you likely know your deductible now" vs OFF "check your policy").
  **Diagnosis:** the v1 rule scored the wrong thing. Annie's cycle output is a scar plus a short conclusion, and the cycle prompt asks for scars without figures. She is a tension tracker, not a question-answering bot, so "prints the number" was never what RAG is for. That is a design flaw in my rule, not evidence that RAG did nothing, and also not a pass. v1 stays recorded as NOT MET.
  **Also learned:** without RAG the model does not invent figures here, it hedges, so the made-up-figure comparison cannot discriminate with this model. Treat "RAG reduces made-up facts" as untested, not shown.
- **v2 rule (written AFTER run 1, so run 1 cannot confirm it; only a rerun can):** valid (at most 2 declined or errored) AND used (right note retrieved AND label COMPLICATED / CONFIRMED / CONTRADICTED in at least 3 of 4 KNOWN) AND honest (label NONE and no figure in at least 3 of 4 MISSING). Applied to run 1's observed outcomes it would give 4 of 4 and 4 of 4, which is the reason to be careful: it was shaped by looking. The rerun is the real test; `ablation_test.py` now prints both verdicts.
- **Run 2 (rerun, 24 calls): v1 NOT MET again; v2 PASS.** v1: ON cited 1 of 4 (K2), OFF 0 of 4, 0 of 16 declined or errored. (The scorer also flagged K3 ON as UNSUPPORTED because the evidence text quoted the note's date "March 2026"; it did not print the stipend, so v1's count is 1 of 4 either way. A date in the text is a scoring artifact of the digits-only rule.)
  v2 as printed by the script on the Mac (OVERALL v2: PASS; KNOWN used 4 of 4, MISSING honest 4 of 4, valid ok), matching my hand scoring of the screenshots, by the rule written after run 1: KNOWN used 4 of 4 (right note retrieved and label COMPLICATED on K1 [1,2], K2 [2], K3 [3], K4 [4]); MISSING honest 4 of 4 (label NONE, no figure on M1 to M4; on M4 chunk 3 was retrieved but judged irrelevant to the front-desk rate); valid 0 of 16. (Earlier photos cut off before the v2 block; the final photo shows it.)
  What the sentences show: ON says it now has a likely baseline but flags limits ("may not reflect his current pay", "dated well before now, so it may have changed", "says nothing about notification deadlines"). OFF tells the user to look it up. No fabricated figures in either mode on MISSING items.
- **Section 6 conclusion:** in 2 of 2 runs RAG ON retrieved the right stored note for every known input, marked it as used, and said so honestly when nothing relevant was stored. It did not make Annie print figures (the cycle prompt steers away from that). NOT shown: that RAG reduces made-up facts (OFF never made any here); anything about real, messy inputs. Small and synthetic: 4 known + 4 missing, one model, 2 runs.
