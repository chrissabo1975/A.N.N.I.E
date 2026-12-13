## A.N.N.I.E. v0.9

ANNIE is an experimental memory architecture inspired by the idea that not all experiences deserve the same level of processing.

Instead of treating memory as a filing cabinet that stores everything equally, ANNIE attempts to identify meaningful tensions within experience and compress them into durable memory objects called **scars**.

A scar is not a summary, note, or fact. A scar is a compressed representation of an unresolved distinction or conflict that may remain useful across many future situations.

Examples:

- "My hand needs a break but rent is due."
  - Scar: *The hand is spent to keep the roof.*

- "I want my friend to review the code, but I'm afraid it isn't ready."
  - Scar: *Shown early, it embarrasses; shown late, it's blind.*

The goal is not to preserve every detail, but to preserve the structural lessons that survive compression.

---
### Under the Hood (v0.9)

* **Local-First & Zero-Bloat:** Runs on a single WAL-mode SQLite database (`annie_seed.db`) with optional offline local embeddings (`sentence-transformers` or `Ollama`).
* **Dual-Layer Memory (Gist vs. Verbatim):** Compressed conceptual **scars** live alongside a non-evicting **hot/cold RAG buffer** (`annie_rag.py`) with bi-temporal timestamps (`event_time` vs. `ingested_at`) to resolve conflicting facts.
* **Two-Pass Self-Verification & Pruning:** Draft scars are tested against stored verbatim chunks before committing (`CONFIRMED` / `COMPLICATED` / `CONTRADICTED`), while clusters of weak scars periodically compress into higher-tension **meta-scars**.

### Quick Trace: Gate & Cycle in Action

```text
> run
Input text: The library closes at 9 PM.
[NO SCAR] A plain statement of schedule; no competing requirements.

> run
Input text: I want my friend to review the code, but I'm afraid it isn't ready.
[RAG] Pass 1: drafting a scar and a search question...
[RAG] Pass 2: tightening against the evidence...
══════════════════════════════════════════════════
PRIME MOVE — Gen 12 [USER]
══════════════════════════════════════════════════
EVIDENCE:     [NONE] No stored notes contradict the draft.
SPLIT:        Seeking external feedback vs. protecting premature work.
TENSION:      Early review catches blind spots, but unpolished code risks reputation.
FAILED MERGE: Waiting until perfection delays feedback until structural flaws are baked in.
SCAR:    Shown early, it embarrasses; shown late, it's blind.
TENSION:      0.60 | WEIGHT: 0.1516
══════════════════════════════════════════════════
```
  
# Core Architecture

ANNIE currently operates through several interacting layers:

### 1. Input Layer

Receives user observations, situations, questions, and experiences.

### 2. Scar Gate

Determines whether an input contains enough structural tension to justify deeper processing.

Examples:

**Accepted**
- competing obligations
- conflicting goals
- difficult decisions
- unresolved dilemmas

**Typically Declined**
- simple facts
- status updates
- calendar events
- neutral observations

If insufficient tension is detected, the input can be stored as ordinary memory without scar formation.

### 3. Prime Move Cycle

When the gate opens, ANNIE applies the Prime Move reasoning cycle:

```text
Split
↓
Tension
↓
Failed Merge
↓
Scar
↓
Decay
```

The cycle attempts to identify the central distinction, the competing requirements, why complete resolution fails, and the residual memory worth preserving.

### 4. Scar Memory

Generated scars are stored as compact memory objects.

Each scar contains:

- text
- tension index
- weight
- lineage
- generation
- domain information

### 5. Associative Memory

Scars can develop relationships with other scars.

Inputs activate related scars through similarity and connection strength, allowing previous structural lessons to influence current reasoning.

### 6. Retrieval Layer

When details are needed, ANNIE can retrieve original information and supporting context.

This allows a separation between:

```text
Facts
and
Meaning
```

The scar preserves the structural lesson.

The retrieval layer preserves supporting details.

---

# Current Hypothesis

ANNIE is an experiment in the idea that memory may function less like storage and more like selective processing.

The architecture investigates whether:

- meaningful tensions are better long-term memory objects than raw facts,
- compressed structural lessons can be reused across domains,
- memory benefits from choosing what deserves deep processing,
- associative recall can support future reasoning.

These are working hypotheses rather than proven claims.

---

# Current Status

ANNIE v0.9 includes:

- Scar formation
- Scar weighting
- Lineage tracking
- Associative memory connections
- Retrieval support
- Scar-gated processing
- Persistent storage

ANNIE should be considered an experimental research project exploring memory, compression, and structural reasoning rather than a production AI system

# Usage

ANNIE uses a persistent SQLite database to maintain memory across sessions.

By default, scars, connections, lineage, and retrieval data are stored in a local database file.

Example:

```bash
export ANNIE_DB=annie.db
python annie_seed_v0_9.py
```

For testing:

```bash
export ANNIE_DB=test.db
python annie_seed_v0_9.py
```

Using separate databases allows different memory populations to be explored without affecting the primary ANNIE memory.

---

# Memory Persistence

ANNIE's memory is externalized rather than stored inside the model.

The database stores:

- scars
- tension scores
- lineage information
- associative links
- retrieval chunks
- metadata

This allows memory to persist across sessions and continue evolving as new experiences are processed.

---

# Project Status

Current development focus:

- Scar gating
- Associative memory
- Retrieval integration
- Memory hierarchy experiments

Future directions being explored:

- Object and action recognition layers
- Intent-directed memory processing
- Multi-layer memory hierarchy
- Improved retrieval selection

These are active research ideas and should not be considered completed features.

> A core design principle of ANNIE is that not every observation deserves scar formation. Inputs may be stored as ordinary memory, processed into scars, or routed to retrieval depending on their structural characteristics.

