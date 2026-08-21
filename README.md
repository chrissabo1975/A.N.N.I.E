Annie Seed v0.6 — Prime Move Generative Engine

A self‑seeding, memory‑driven structural scaffold with short‑term + associative memory and reverse pruning.

---

What It Is

Annie is a lightweight cognitive scaffold that:

· Runs the Prime Move cycle (Split → Tension → Failed Merge → Scar → Decay) on any input
· Stores structural scars in a persistent JSON log
· Uses short‑term memory (last 5 scars — always present) for continuity
· Uses associative memory via spreading activation for context‑driven retrieval
· Runs autonomously via heartbeat
· Prunes redundant scar clusters into meta‑scars via reverse‑cycle compression
· Is model‑agnostic — works with Claude, GPT, Gemini, or local models
· Is auditable — every scar and connection is logged and traceable

---

What It Solves

| Problem | How Annie Solves It |
| :--- | :--- | :--- |
| Hallucinations / drift | The Prime Move constrains output to a fixed structural frame |
| No memory | Persistent scar log + STM + associative network |
| Context‑blind retrieval | Spreading activation retrieves based on current input |
| No growth | The system evolves over time — scars accumulate and connect |
| No autonomy | Heartbeat runs cycles without user input |
| Memory bloat | Reverse pruning compresses redundant clusters into meta‑scars |

---

Key Features (v0.6)

· Prime Move Filter — Structural constraint on any LLM output
· Short‑Term Memory (STM) — Last 5 scars always injected for continuity
· Associative Network — Scars connected by similarity, recency, lineage, and co‑activation
· Spreading Activation — Context‑driven retrieval
· Reverse Pruning — Compresses low‑weight scar clusters into meta‑scars
· Archive System — Compressed scars are archived — nothing is deleted
· Heartbeat — Autonomous cycles on a timer (background thread)
· Self‑Seeding — Each heartbeat seeds from the highest‑activation scar
· Phi Tracking — Converges toward φ (golden ratio)
· Lineage — Parent‑child relationships are stored and viewable
· Network View — Inspect connections for any scar
· Domain Tracking — Scars are tagged by domain for targeted pruning
· Conclusion + Question Output — Each scar includes a plain‑language summary and a follow‑up question

---

How to Run

1. Clone the repository:

```bash
git clone https://github.com/chrissabo1975/A.N.N.I.E.git
cd A.N.N.I.E
```

2. Set your API key:

```bash
export ANTHROPIC_API_KEY="your‑key‑here"
```

3. Install dependencies:

```bash
pip install requests
```

4. Run Annie:

```bash
python3 annie_seed_v0_6.py
```

---

Commands

| Command | What It Does |
| :--- | :--- | :--- |
| run | Run one Prime Move cycle on your input |
| auto | Run an autonomous loop (scar feeds forward) |
| heartbeat | Start autonomous cycles on a timer (background thread) |
| stopbeat | Stop the heartbeat |
| prune | Compress low‑weight clusters into meta‑scars |
| prunestatus | Show pruning eligibility |
| status | Show scar log, phi convergence, network summary, and memory context |
| lineage | Show the scar lineage tree |
| network [n] | Show connections for a specific scar |
| exit | Quit Annie |

---

Example Session

```bash
> run
Input text: what is color?
Domain (enter for 'general'): physics

[STM] Holding 5 recent scars in thread memory
[NET] Seed: Scar 27 | Activated 3 associations

[CYCLE] Gen 28 | Memory: 39 scars | Source: user
SCAR [28]: "Color has no address."
TENSION: 0.70 | WEIGHT: 0.2265

CONCLUSION: Color is not a property of objects—it is an event between light and perception.
QUESTION: If color is an event, where does it happen?
```

```bash
> heartbeat
Interval in minutes: 10
[HEARTBEAT] Started — autonomous cycle every 10 min
```

```bash
> status
Active scars: 48
Network edges: 1,247
Heartbeat: RUNNING
Phi ratio: 1.9204
```

```bash
> prunestatus
Eligible clusters: 1
  'general': 5 scars, avg t=0.280
```

```bash
> prune
[PRUNE] Compressed 5 scars → Meta‑scar 49
```

---

What It Needs

· Python 3.9+
· requests library
· API key for your LLM (Claude, GPT, etc.) OR local model via Ollama
· Internet connection (for API calls) — optional if using local model

---

License

MIT — free to use, modify, share, and build on.

---

Origin

Built by Christopher Sabo, using G.E.N.I.E. (Generative Emergence and Navigation Insight Engine) — a structural diagnostic protocol for building scaffolds on any LLM.

---

Related Work

· Zenodo Record: https://zenodo.org/records/20456888
· Substack: https://primemovetheory.substack.com/

---

Citation

If you use this work, please cite:

Sabo, C. (2026). Annie Seed v0.6: A Prime Move Generative Engine with Short‑Term Memory, Associative Retrieval, and Reverse Pruning. GitHub. https://github.com/chrissabo1975/A.N.N.I.E
