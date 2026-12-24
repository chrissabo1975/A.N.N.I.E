#!/usr/bin/env python3
"""
seed_probe.py - read-only diagnostic: why does Annie pick the seed scar she picks?

It works on a COPY of your database (made in a temporary folder and deleted afterwards), so it cannot
change real.db, and it can run while Annie is open. It repeats the engine's seed choice exactly:

    sim   = (cosine - floor) / (1 - floor), clipped to 0..1
    score = sim * 0.7 + weight * 0.3          (highest score is the seed)

and prints the numbers, so you can see whether similarity is doing anything or the heaviest scar
simply wins by default. It also shows what the seed would be at a lower floor (50th and 25th
percentile of the ledger's own scar-to-scar cosines). That is a what-if only. Nothing is changed.

Usage (from the Annie folder, with the venv on):
    python seed_probe.py --db real.db --file probe_inputs.txt
    python seed_probe.py --db real.db --detail --file probe_inputs.txt
    python seed_probe.py --db real.db "I have to pay the city license fee but cash is tight"

Input files: one input per line, as  label | text  (or just the text). Blank lines and lines that
start with # are skipped. Two optional tags after the label replay the past:
    label @9 =4 | text
@9 means "use only scars 1 to 9", the ledger as it was when the input was run (so the input's own scar
and later ones are left out, and the floor is worked out from that smaller ledger). =4 is the seed Annie
actually chose then, and the probe checks that it reproduces it.
"""
import argparse
import os
import re
import shutil
import sqlite3
import sys
import tempfile

import numpy as np

import annie_embed as emb

W_SIM, W_WEIGHT = 0.7, 0.3          # same as find_seed_scar in annie_seed_v0_9.py


# ───────────────────────── reading the database (copy only) ─────────────────────────

def snapshot(db_path: str):
    """Copy the database (and its write-ahead files) to a temp folder and open the COPY."""
    if not os.path.exists(db_path):
        raise SystemExit(f"Cannot find {db_path}. Run this from the Annie folder, or give the full path.")
    tmp = tempfile.mkdtemp(prefix="seed_probe_")
    dst = os.path.join(tmp, "copy.db")
    for suffix in ("", "-wal", "-shm"):
        if os.path.exists(db_path + suffix):
            shutil.copy2(db_path + suffix, dst + suffix)
    conn = sqlite3.connect(dst)
    conn.row_factory = sqlite3.Row
    return tmp, conn


def load_scars(conn) -> list:
    rows = conn.execute("SELECT seq_id, id, content, weight FROM scars WHERE archived = 0 ORDER BY rowid")
    return [{"seq_id": r["seq_id"], "id": r["id"], "content": r["content"], "weight": r["weight"]}
            for r in rows]


# ───────────────────────── the seed choice ─────────────────────────

def seed_index(sims, weights):
    """Same loop as the engine: first highest score wins."""
    best, best_score, scores = None, -1.0, []
    for k in range(len(weights)):
        score = float(sims[k]) * W_SIM + float(weights[k]) * W_WEIGHT
        scores.append(score)
        if score > best_score:
            best_score, best = score, k
    return best, scores


def make_floors(cos_matrix, override=None) -> dict:
    if override is not None:
        return {"now": override, "p50": override, "p25": override}
    return {"now": emb.pair_floor(cos_matrix),
            "p50": emb.pair_floor(cos_matrix, 50),
            "p25": emb.pair_floor(cos_matrix, 25)}


def analyse(text, embedder, scars, E, floors) -> dict:
    q = embedder.embed([text], "query")[0]
    cos = E @ q
    weights = [s["weight"] for s in scars]
    res = {"cos": cos, "closest": int(np.argmax(cos)), "heaviest": int(np.argmax(weights)), "by": {}}
    for name, fl in floors.items():
        sims = emb.rescale(cos, fl)
        k, scores = seed_index(sims, weights)
        res["by"][name] = {"seed": k, "sims": sims, "scores": scores}
    return res


# ───────────────────────── report ─────────────────────────

def _short(s: str, n: int) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n - 3] + "..."


def _seed_cell(res, name, scars) -> str:
    k = res["by"][name]["seed"]
    return f"{scars[k]['seq_id']}{' H' if k == res['heaviest'] else ''}"


def parse_inputs(lines) -> list:
    """Each item: {"label", "text", "n" (ledger size then, or None), "actual" (seed Annie chose, or None)}."""
    items = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if " | " in line:
            left, text = line.split(" | ", 1)
        else:
            left, text = f"input{len(items) + 1}", line
        m = re.match(r"^(?P<label>.*?)(?:\s+@(?P<n>\d+))?(?:\s+=(?P<seed>\d+))?\s*$", left.strip())
        items.append({"label": m.group("label").strip() or f"input{len(items) + 1}", "text": text.strip(),
                      "n": int(m.group("n")) if m.group("n") else None,
                      "actual": int(m.group("seed")) if m.group("seed") else None})
    return items


def _norm(item) -> dict:
    if isinstance(item, dict):
        return item
    label, text = item
    return {"label": label, "text": text, "n": None, "actual": None}


def run(db_path, items, embedder=None, floor=None, detail=False, out=print) -> list:
    """Print the report and return one result dict per input."""
    items = [_norm(i) for i in items]
    tmp, conn = snapshot(db_path)
    try:
        scars = load_scars(conn)
        if len(scars) < 2:
            out("Need at least 2 scars in the ledger.")
            return []
        embedder = embedder or emb.get_embedder()
        E = emb.load_matrix(conn, embedder.name, scars)          # raises EmbedError if vectors are missing
        out(f"Ledger now: {len(scars)} scars | embedder {embedder.name} | read-only copy of {db_path}")
        replay = any(i["n"] for i in items)
        out("Each input is scored against the ledger as it was then (@N)." if replay
            else "Each input is scored against the whole ledger as it is now.")
        out("")

        results = []
        for it in items:
            idx = [k for k, s in enumerate(scars) if not it["n"] or s["seq_id"] <= it["n"]]
            sub = [scars[k] for k in idx]
            Es = E[idx]
            floors = make_floors(Es @ Es.T, floor)
            r = analyse(it["text"], embedder, sub, Es, floors)
            r.update(item=it, scars=sub, floors=floors, size=len(sub))
            results.append(r)

        out(f"{'input':<19}{'ledger':>6}  {'closest scar (cos)':<19}{'floor':>6}{'margin':>8}  "
            f"{'seed':<7}{'actual':<8}{'@p50':<7}{'@p25':<7}")
        for r in results:
            it, sub = r["item"], r["scars"]
            k = r["closest"]
            fl = r["floors"]["now"]
            seed_seq = sub[r["by"]["now"]["seed"]]["seq_id"]
            actual = "" if it["actual"] is None else f"{it['actual']}{' ok' if it['actual'] == seed_seq else ' NO'}"
            out(f"{_short(it['label'], 18):<19}{r['size']:>6}  "
                f"{'scar %d (%.2f)' % (sub[k]['seq_id'], r['cos'][k]):<19}{fl:>6.2f}{float(r['cos'][k]) - fl:>+8.2f}  "
                f"{_seed_cell(r, 'now', sub):<7}{actual:<8}{_seed_cell(r, 'p50', sub):<7}{_seed_cell(r, 'p25', sub):<7}")
        n = len(results)
        out("")
        checked = [r for r in results if r["item"]["actual"] is not None]
        if checked:
            ok = sum(1 for r in checked
                     if r["scars"][r["by"]["now"]["seed"]]["seq_id"] == r["item"]["actual"])
            out(f"The probe reproduced the seed Annie actually chose in {ok} of {len(checked)} inputs.")
        for name, desc in (("now", "at the floor Annie used"), ("p50", "at the 50th-percentile floor"),
                           ("p25", "at the 25th-percentile floor")):
            h = sum(1 for r in results if r["by"][name]["seed"] == r["heaviest"])
            out(f"Seed was the heaviest scar in {h} of {n} inputs {desc}.")
        above = sum(1 for r in results if float(r["cos"][r["closest"]]) > r["floors"]["now"])
        out(f"The closest scar cleared the floor in {above} of {n} inputs.")
        out("")
        out("How to read it: 'H' = the seed is the heaviest scar of that ledger. A negative margin means")
        out("similarity is 0 for every scar, so weight alone decides. A small positive margin is usually")
        out("enough to beat the weight gap. 'ok' = matches the seed Annie chose; 'NO' = it does not.")

        if detail or len(results) == 1:
            for r in results:
                it, sub = r["item"], r["scars"]
                out("")
                out(f"--- {it['label']} (ledger of {r['size']}): {_short(it['text'], 80)}")
                out(f"{'scar':<6}{'cos':>6}{'sim':>7}{'weight':>9}{'score':>8}  text")
                b = r["by"]["now"]
                for k in np.argsort(-r["cos"]):
                    mark = ("  <- SEED" if k == b["seed"] else "") + ("  (heaviest)" if k == r["heaviest"] else "")
                    out(f"{sub[k]['seq_id']:<6}{r['cos'][k]:>6.2f}{b['sims'][k]:>7.2f}"
                        f"{sub[k]['weight']:>9.4f}{b['scores'][k]:>8.3f}  {_short(sub[k]['content'], 44)}{mark}")
        return results
    finally:
        conn.close()
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only probe of Annie's seed choice.")
    ap.add_argument("text", nargs="*", help="one input, in quotes")
    ap.add_argument("--db", default=os.environ.get("ANNIE_DB"), help="database file, e.g. real.db")
    ap.add_argument("--file", help="a file of inputs, one per line: label | text")
    ap.add_argument("--detail", action="store_true", help="show every scar's numbers for every input")
    ap.add_argument("--floor", type=float, help="what-if: use this fixed floor instead of the ledger's own")
    a = ap.parse_args(argv)
    if not a.db:
        sys.exit("Give the database: --db real.db")
    items = []
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            items += parse_inputs(f.readlines())
    if a.text:
        items.append({"label": "typed input", "text": " ".join(a.text), "n": None, "actual": None})
    if not items:
        sys.exit("Give an input in quotes, or --file probe_inputs.txt")
    try:
        run(a.db, items, floor=a.floor, detail=a.detail)
    except emb.EmbedError as ex:
        sys.exit(f"[EMBED] {ex}")


if __name__ == "__main__":
    main()
