"""
annie_embed.py — embeddings for ANNIE_SEED v0.8.

Replaces exact keyword overlap with cosine similarity between sentence embeddings,
and gives you a hand-labelled retrieval test so you can check that it actually helps.

Backends (pick with the ANNIE_EMBED environment variable):
  local   sentence-transformers on your own machine. No key, no network after the
          first model download.           pip install sentence-transformers numpy
  ollama  a local Ollama server.           ollama pull nomic-embed-text
  voyage  Voyage AI over HTTP. Needs VOYAGE_API_KEY. Your scar text leaves your machine.

Model: ANNIE_EMBED_MODEL overrides the default for the chosen backend.

Vectors are stored in the `embeddings` table of the Annie database, keyed by
(scar, model), so vectors from different models are never mixed.
"""

import json
import os
import random
import sqlite3

import numpy as np
import requests

import annie_db as db

DEFAULTS = {
    "local": "all-MiniLM-L6-v2",
    "ollama": "nomic-embed-text",
    "voyage": "voyage-4-lite",
}
VOYAGE_URL = "https://ai.mongodb.com/v1/embeddings"   # Atlas model API keys.
# A key from the older Voyage platform uses https://api.voyageai.com/v1/embeddings:
# set ANNIE_VOYAGE_URL to that instead.

FALLBACK_FLOOR = 0.30      # used when the ledger is too small to calibrate
MIN_SCARS_TO_CALIBRATE = 8
DEFAULT_PERCENTILE = 75    # background level: the 75th percentile of all pairwise cosines


class EmbedError(RuntimeError):
    pass


def _normalize(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=np.float32)
    norms = np.linalg.norm(a, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return a / norms


# ───────────────────────── backends ─────────────────────────

class LocalEmbedder:
    def __init__(self, model: str):
        self.model = model
        self.name = f"local:{model}"
        self._m = None

    def embed(self, texts, kind="document") -> np.ndarray:
        if self._m is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError:
                raise EmbedError("sentence-transformers is not installed. "
                                 "Run: pip install sentence-transformers")
            self._m = SentenceTransformer(self.model)
        v = self._m.encode(list(texts), convert_to_numpy=True, show_progress_bar=False)
        return _normalize(v)


class OllamaEmbedder:
    def __init__(self, model: str):
        self.model = model
        self.name = f"ollama:{model}"
        self.host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")

    def embed(self, texts, kind="document") -> np.ndarray:
        prefix = ""
        if "nomic" in self.model:   # nomic models expect a task prefix
            prefix = "search_query: " if kind == "query" else "search_document: "
        try:
            r = requests.post(f"{self.host}/api/embed",
                              json={"model": self.model, "input": [prefix + t for t in texts]},
                              timeout=120)
            r.raise_for_status()
        except requests.exceptions.ConnectionError:
            raise EmbedError(f"Cannot reach Ollama at {self.host}. Is it running? "
                             f"(ollama pull {self.model})")
        return _normalize(np.array(r.json()["embeddings"], dtype=np.float32))


class VoyageEmbedder:
    def __init__(self, model: str):
        self.model = model
        self.name = f"voyage:{model}"

    def embed(self, texts, kind="document") -> np.ndarray:
        key = os.environ.get("VOYAGE_API_KEY")
        if not key:
            raise EmbedError("VOYAGE_API_KEY is not set.")
        url = os.environ.get("ANNIE_VOYAGE_URL", VOYAGE_URL)
        r = requests.post(url, headers={"Authorization": f"Bearer {key}",
                                        "Content-Type": "application/json"},
                          json={"input": list(texts), "model": self.model,
                                "input_type": "query" if kind == "query" else "document"},
                          timeout=60)
        if r.status_code != 200:
            raise EmbedError(f"Voyage returned {r.status_code}: {r.text[:200]}")
        data = sorted(r.json()["data"], key=lambda d: d["index"])
        return _normalize(np.array([d["embedding"] for d in data], dtype=np.float32))


def get_embedder():
    backend = os.environ.get("ANNIE_EMBED", "local").lower()
    if backend not in DEFAULTS:
        raise EmbedError(f"ANNIE_EMBED must be one of {sorted(DEFAULTS)}, not {backend!r}")
    model = os.environ.get("ANNIE_EMBED_MODEL") or DEFAULTS[backend]
    return {"local": LocalEmbedder, "ollama": OllamaEmbedder, "voyage": VoyageEmbedder}[backend](model)


def describe() -> str:
    backend = os.environ.get("ANNIE_EMBED", "local").lower()
    return f"{backend}:{os.environ.get('ANNIE_EMBED_MODEL') or DEFAULTS.get(backend, '?')}"


# ───────────────────────── storage ─────────────────────────

def count_embedded(conn: sqlite3.Connection, model: str, scars: list) -> int:
    have = {r[0] for r in conn.execute("SELECT scar_id FROM embeddings WHERE model = ?", (model,))}
    return sum(1 for s in scars if s["id"] in have)


def ensure_embeddings(conn: sqlite3.Connection, embedder, scars: list, batch: int = 64) -> int:
    """Embed any scar that has no vector for this model yet. Returns how many were added."""
    have = {r[0] for r in conn.execute("SELECT scar_id FROM embeddings WHERE model = ?",
                                       (embedder.name,))}
    todo = [s for s in scars if s["id"] not in have]
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        vecs = embedder.embed([s["content"] for s in chunk], "document")
        with db.tx(conn):
            for s, v in zip(chunk, vecs):
                conn.execute("INSERT OR REPLACE INTO embeddings (scar_id, model, dim, vector) "
                             "VALUES (?,?,?,?)",
                             (s["id"], embedder.name, int(v.shape[0]),
                              np.asarray(v, dtype=np.float32).tobytes()))
    return len(todo)


def load_matrix(conn: sqlite3.Connection, model: str, scars: list) -> np.ndarray:
    """Vectors for `scars`, in order. Raises if any are missing."""
    rows = {r["scar_id"]: np.frombuffer(r["vector"], dtype=np.float32)
            for r in conn.execute("SELECT scar_id, vector FROM embeddings WHERE model = ?", (model,))}
    missing = [s["seq_id"] for s in scars if s["id"] not in rows]
    if missing:
        raise EmbedError(f"No {model} vectors for scars {missing[:5]}. Run `embed`.")
    return np.vstack([rows[s["id"]] for s in scars])


# ───────────────────────── similarity ─────────────────────────

def pair_floor(cos: np.ndarray, pct: float = None) -> float:
    """
    Cosine scores from sentence embeddings are rarely near zero, even for unrelated text,
    and the typical level differs between models. So similarity is measured above a floor:
    the `pct`-th percentile of this ledger's own pairwise cosines (its background level).
    Set ANNIE_SIM_FLOOR to a number to override.
    """
    env = os.environ.get("ANNIE_SIM_FLOOR")
    if env:
        return float(env)
    n = cos.shape[0]
    if n < MIN_SCARS_TO_CALIBRATE:
        return FALLBACK_FLOOR
    pct = pct if pct is not None else float(os.environ.get("ANNIE_SIM_PCT", DEFAULT_PERCENTILE))
    off = cos[~np.eye(n, dtype=bool)]
    return float(np.clip(np.percentile(off, pct), 0.0, 0.9))


def rescale(cos, floor: float):
    """Map cosine to 0..1: anything at or below the floor is 0, a perfect match is 1."""
    return np.clip((np.asarray(cos) - floor) / (1.0 - floor), 0.0, 1.0)


def calibration_report(cos: np.ndarray) -> dict:
    n = cos.shape[0]
    if n < 3:
        return {"ready": False, "n": n}
    off = cos[~np.eye(n, dtype=bool)]
    floor = pair_floor(cos)
    return {"ready": True, "n": n, "pairs": int(off.size),
            "percentiles": {p: float(np.percentile(off, p)) for p in (10, 50, 75, 90, 99)},
            "floor": floor, "frac_above_floor": float((off > floor).mean())}


# ───────────────────────── retrieval test ─────────────────────────

def write_eval_template(path: str, scars: list) -> None:
    spec = {
        "instructions": ("For each query, list the seq_id of every scar that SHOULD come back. "
                         "Write queries in your own words, ideally not copying a scar's wording. "
                         "Aim for 10 or more. Delete the examples."),
        "queries": [
            {"query": "an example question in your own words", "expected": []},
            {"query": "another example", "expected": []},
        ],
        "ledger_for_reference": [{"seq_id": s["seq_id"], "content": s["content"]} for s in scars],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)


def _rank(scores, rng) -> list:
    """Indices sorted best-first. Ties are broken at random, so a tie behaves like chance."""
    idx = list(range(len(scores)))
    rng.shuffle(idx)
    idx.sort(key=lambda i: -scores[i])
    return idx


def _metrics(ranked: list, expected: set) -> dict:
    first = next((r for r, i in enumerate(ranked) if i in expected), None)
    return {"hit1": float(ranked[0] in expected),
            "recall5": len(set(ranked[:5]) & expected) / len(expected),
            "mrr": 0.0 if first is None else 1.0 / (first + 1)}


def run_eval(path: str, scars: list, conn: sqlite3.Connection, embedder, keyword_fn, seed: int = 0):
    """
    Compare keyword overlap with embedding cosine on hand-labelled queries.
    Direct ranking of every active scar. No spreading activation, so it isolates
    the similarity measure.
    """
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    queries = [q for q in spec.get("queries", []) if q.get("expected")]
    if not queries:
        return None
    ensure_embeddings(conn, embedder, scars)
    E = load_matrix(conn, embedder.name, scars)
    Q = embedder.embed([q["query"] for q in queries], "query")
    cos = Q @ E.T
    seq_to_idx = {s["seq_id"]: i for i, s in enumerate(scars)}
    rng = random.Random(seed)

    rows, unknown = [], []
    for qi, q in enumerate(queries):
        expected = {seq_to_idx[x] for x in q["expected"] if x in seq_to_idx}
        unknown += [x for x in q["expected"] if x not in seq_to_idx]
        if not expected:
            continue
        kw_scores = [keyword_fn(q["query"], s["content"]) for s in scars]
        rows.append({
            "query": q["query"],
            "kw_all_zero": max(kw_scores) == 0,
            "keyword": _metrics(_rank(kw_scores, rng), expected),
            "embedding": _metrics(_rank(cos[qi].tolist(), rng), expected),
        })
    if not rows:
        return None
    avg = {m: {k: sum(r[m][k] for r in rows) / len(rows) for k in ("hit1", "recall5", "mrr")}
           for m in ("keyword", "embedding")}
    return {"n": len(rows), "rows": rows, "average": avg, "unknown_seq_ids": sorted(set(unknown)),
            "keyword_zero_queries": sum(r["kw_all_zero"] for r in rows), "model": embedder.name}
