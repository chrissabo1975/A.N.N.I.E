"""
annie_db.py — SQLite storage for ANNIE_SEED.

Replaces the three JSON files (scars, lineage, archive) used by
annie_seed_v0_6_1.py. Also holds the v0.7 weight formula and trend readout.

Usage:
    python annie_db.py migrate            # JSON -> SQLite (JSON files are left untouched)
    python annie_db.py verify             # compare the database against the JSON files
    python annie_db.py export out.json    # SQLite -> JSON (same schema as annie_seed_scars.json)
    python annie_db.py trend              # v0.7 trend readout

Notes:
    * Each thread must open its own connection (call connect() in the heartbeat thread).
    * Migrated scars keep their original weight and are marked weight_version = 1.
      Scars written with the v0.7 formula are weight_version = 2. The trend
      readout only uses version 2, because the tension scales differ.
"""

import argparse
import datetime
import json
import math
import os
import random
import sqlite3
import sys
import threading
import uuid
from contextlib import contextmanager

DB_PATH = "annie_seed.db"
SCARS_JSON = "annie_seed_scars.json"
LINEAGE_JSON = "annie_seed_lineage.json"
ARCHIVE_JSON = "annie_seed_archive.json"

# Schema history. The version is a label recorded after an upgrade. The upgrade itself is decided by
# what is actually in the file (which columns and tables exist), not by this number.
#   1  v0.7 - v0.8: scars, scar_parents, connections, lineage, embeddings
#   2  v0.9: adds chunks, chunk_embeddings, scar_sources and the evidence_label / evidence_check columns
#   3  v0.9 + no-scar gate: adds declined_inputs
SCHEMA_VERSION = 3
LENGTH_FLOOR = 30          # v0.7: scars shorter than this are weighed as if 30 chars
TREND_WINDOW = 5           # v0.7: last 5 weights vs the 5 before
PHI = (1 + math.sqrt(5)) / 2

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scars (
    id              TEXT PRIMARY KEY,            -- uuid, same as the JSON "id"
    seq_id          INTEGER NOT NULL,            -- human-facing sequence number
    content         TEXT NOT NULL,
    tension_index   REAL NOT NULL,
    tension_anchor  TEXT,                        -- v0.7: which anchor level and why
    weight          REAL NOT NULL,
    weight_version  INTEGER NOT NULL DEFAULT 1,  -- 1 = original formula, 2 = v0.7
    generation      INTEGER NOT NULL,
    parent_chunk_id TEXT,
    source          TEXT NOT NULL DEFAULT 'user',
    domain          TEXT NOT NULL DEFAULT 'general',
    is_meta_scar    INTEGER NOT NULL DEFAULT 0,
    archived        INTEGER NOT NULL DEFAULT 0,  -- replaces the separate archive file
    compressed_into TEXT,                        -- id of the meta-scar, if archived by pruning
    evidence_label  TEXT,                        -- v0.9: CONFIRMED / COMPLICATED / CONTRADICTED / UNRESOLVED / NONE (the model's own judgment)
    evidence_check  TEXT,                        -- v0.9: the sentence that came with the label
    created_at      TEXT DEFAULT (datetime('now'))   -- NULL for migrated rows
);
-- seq_id must be unique among active scars only. After pruning, the old code
-- can reuse a sequence number that an archived scar still holds.
CREATE UNIQUE INDEX IF NOT EXISTS ux_scars_active_seq
    ON scars(seq_id) WHERE archived = 0;
CREATE INDEX IF NOT EXISTS ix_scars_domain ON scars(domain, archived);
CREATE INDEX IF NOT EXISTS ix_scars_weight ON scars(weight);

-- parent_scar_ids. parent_id is deliberately not a foreign key:
-- a parent may have been archived or pruned.
CREATE TABLE IF NOT EXISTS scar_parents (
    scar_id   TEXT NOT NULL,
    parent_id TEXT NOT NULL,
    PRIMARY KEY (scar_id, parent_id),
    FOREIGN KEY (scar_id) REFERENCES scars(id) ON DELETE CASCADE
);

-- Replaces the nested "connections" dict inside every scar.
CREATE TABLE IF NOT EXISTS connections (
    src           TEXT NOT NULL,
    dst           TEXT NOT NULL,
    total         REAL NOT NULL,
    similarity    REAL NOT NULL DEFAULT 0,
    recency       REAL NOT NULL DEFAULT 0,
    lineage       REAL NOT NULL DEFAULT 0,
    co_activation REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (src, dst),
    FOREIGN KEY (src) REFERENCES scars(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS ix_conn_src_total ON connections(src, total DESC);

CREATE TABLE IF NOT EXISTS lineage (
    row_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    chunk_id      TEXT NOT NULL,
    scar_id       TEXT NOT NULL,
    chunk_preview TEXT,
    generation    INTEGER
);
CREATE INDEX IF NOT EXISTS ix_lineage_scar ON lineage(scar_id);

-- RAG layer (v0.9): verbatim notes, kept alongside the scars.
-- ingested_at is TRANSACTION time (when Annie learned it); event_time is VALID time
-- (when it was true, or said). Two timestamps are the groundwork for bi-temporal tracking.
CREATE TABLE IF NOT EXISTS chunks (
    id          TEXT PRIMARY KEY,
    chunk_no    INTEGER NOT NULL UNIQUE,            -- "RAG 1", "RAG 2" ... never reused
    text        TEXT NOT NULL,
    source      TEXT,                               -- where it came from
    tier        TEXT NOT NULL DEFAULT 'hot',        -- 'hot' = recent buffer, 'cold' = archive (still searchable)
    uses        INTEGER NOT NULL DEFAULT 0,         -- times it was retrieved into a cycle
    ingested_at TEXT DEFAULT (datetime('now')),
    event_time  TEXT                                -- optional, YYYY-MM-DD
);
CREATE TABLE IF NOT EXISTS chunk_embeddings (
    chunk_id TEXT NOT NULL,
    model    TEXT NOT NULL,
    dim      INTEGER NOT NULL,
    vector   BLOB NOT NULL,
    PRIMARY KEY (chunk_id, model),
    FOREIGN KEY (chunk_id) REFERENCES chunks(id) ON DELETE CASCADE
);
-- Which chunks were put in front of the model when a scar was made (provenance).
CREATE TABLE IF NOT EXISTS scar_sources (
    scar_id  TEXT NOT NULL,
    chunk_id TEXT NOT NULL,
    PRIMARY KEY (scar_id, chunk_id),
    FOREIGN KEY (scar_id) REFERENCES scars(id) ON DELETE CASCADE,
    FOREIGN KEY (chunk_id) REFERENCES chunks(id) ON DELETE CASCADE
);

-- Inputs the engine declined to make a scar from (no genuine conflict). Kept so false negatives can be reviewed.
CREATE TABLE IF NOT EXISTS declined_inputs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    input      TEXT NOT NULL,
    reason     TEXT,
    domain     TEXT,
    source     TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Reserved for the embeddings step. Unused until then.
-- Vectors from different models are not comparable, so the model is part of the key.
CREATE TABLE IF NOT EXISTS embeddings (
    scar_id TEXT NOT NULL,
    model   TEXT NOT NULL,
    dim     INTEGER NOT NULL,
    vector  BLOB NOT NULL,
    PRIMARY KEY (scar_id, model),
    FOREIGN KEY (scar_id) REFERENCES scars(id) ON DELETE CASCADE
);
"""


# ───────────────────────── connection / transactions ─────────────────────────

def connect(path: str = DB_PATH) -> sqlite3.Connection:
    """Open a connection. Call this once per thread."""
    conn = sqlite3.connect(path, timeout=30, isolation_level=None)  # we manage transactions
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")      # readers don't block the writer
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def tx(conn: sqlite3.Connection):
    """One write transaction. BEGIN IMMEDIATE takes the write lock up front."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise


NEW_SCAR_COLUMNS = {"evidence_label": "TEXT", "evidence_check": "TEXT"}


NEW_TABLES = {"chunks", "chunk_embeddings", "scar_sources", "declined_inputs"}


def _ensure_columns(conn: sqlite3.Connection) -> None:
    """Databases made by an earlier version get any new scar columns added in place."""
    have = {r[1] for r in conn.execute("PRAGMA table_info(scars)")}
    for col, typ in NEW_SCAR_COLUMNS.items():
        if col not in have:
            try:
                conn.execute(f"ALTER TABLE scars ADD COLUMN {col} {typ}")
            except sqlite3.OperationalError as ex:
                if "duplicate column" not in str(ex).lower():   # another thread or process got there first
                    raise


def _upgrade_needed(conn: sqlite3.Connection) -> bool:
    """True when this database holds scars AND is missing something the current schema adds."""
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if "scars" not in tables:
        return False
    cols = {r[1] for r in conn.execute("PRAGMA table_info(scars)")}
    missing_cols = set(NEW_SCAR_COLUMNS) - cols
    missing_tables = NEW_TABLES - tables
    if not missing_cols and not missing_tables:
        return False
    return conn.execute("SELECT 1 FROM scars LIMIT 1").fetchone() is not None   # empty: nothing to lose


def _stamp() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def _reserve_backup_path(path: str) -> str:
    """A backup filename that does not exist yet. The file is created exclusively, so two
    upgrades can never write to, or overwrite, the same backup."""
    n = 0
    while True:
        name = f"{path}.pre-upgrade-{_stamp()}" + (f"-{n}" if n else "") + ".bak"
        try:
            os.close(os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            return name
        except FileExistsError:
            n += 1


def _backup_if_upgrading(conn: sqlite3.Connection):
    """
    If an upgrade is about to change a database that holds scars, copy it first to
    <name>.pre-upgrade-<UTC time>.bak using SQLite's backup API (safe while in use).
    Returns the backup path, or None when no upgrade is needed.
    """
    if not _upgrade_needed(conn):
        return None
    path = next((r[2] for r in conn.execute("PRAGMA database_list") if r[1] == "main"), "")
    if not path:
        return None
    backup_path = _reserve_backup_path(path)
    if not _upgrade_needed(conn):          # another thread upgraded it while we were reserving a name
        os.remove(backup_path)
        return None
    dest = sqlite3.connect(backup_path)
    try:
        conn.backup(dest)
    finally:
        dest.close()
    return backup_path


def get_schema_version(conn: sqlite3.Connection):
    row = conn.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
    return int(row[0]) if row else None


_INIT_LOCK = threading.Lock()


def init_db(conn: sqlite3.Connection):
    """
    Create or upgrade the schema. Returns the path of a pre-upgrade backup if one was made.
    Threads in one process take turns, so only the first one upgrades and backs up. Separate
    processes opening an old database at the very same instant can each make a backup; the
    earliest by filename is the clean one.
    """
    with _INIT_LOCK:
        backup = _backup_if_upgrading(conn)
        conn.executescript(SCHEMA)
        _ensure_columns(conn)
        conn.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('schema_version', ?)",
                     (str(SCHEMA_VERSION),))
        conn.execute("UPDATE meta SET value = ? WHERE key = 'schema_version' AND value != ?",
                     (str(SCHEMA_VERSION), str(SCHEMA_VERSION)))
    return backup


# ───────────────────────── weights and trend (v0.7) ─────────────────────────

def compute_weight_v1(content: str, tension_index: float) -> float:
    """Original formula (annie_seed_v0_6_1.py)."""
    if not content:
        return 0.0
    return tension_index / math.log(len(content) + 1)


def compute_weight_v2(content: str, tension_index: float) -> float:
    """v0.7: same formula with a length floor, so very short scars get no extra boost."""
    if not content:
        return 0.0
    return tension_index / math.log(max(len(content), LENGTH_FLOOR) + 1)


def trend_readout(conn: sqlite3.Connection) -> dict:
    """
    v0.7 trend: sum of the last 5 weights / sum of the 5 before them.
    Uses active, weight_version = 2 scars only. Needs 10.
    Does NOT average consecutive ratios: on noisy data that average sits above 1
    even when nothing is happening.
    """
    rows = conn.execute(
        "SELECT weight FROM scars WHERE archived = 0 AND weight_version = 2 AND weight > 0 "
        "ORDER BY seq_id").fetchall()
    w = [r["weight"] for r in rows]
    need = 2 * TREND_WINDOW
    if len(w) < need:
        return {"ready": False, "have": len(w), "need": need}
    recent = sum(w[-TREND_WINDOW:])
    prior = sum(w[-need:-TREND_WINDOW])
    ratio = recent / prior
    return {"ready": True, "have": len(w), "ratio": ratio,
            "dist_from_phi": abs(ratio - PHI)}


def trend_null(conn: sqlite3.Connection, n: int = 2000, seed: int = None) -> dict:
    """
    Shuffle test for the trend readout. Takes the same 10 weights the readout uses,
    shuffles their order n times, and reports how often a random order gives a ratio
    at least as large as the observed one, and how often it lands within 0.05 of phi.
    With only 10 points this is crude. It shows how easily chance alone produces a reading.
    """
    rows = conn.execute(
        "SELECT weight FROM scars WHERE archived = 0 AND weight_version = 2 AND weight > 0 "
        "ORDER BY seq_id").fetchall()
    w = [r["weight"] for r in rows]
    need = 2 * TREND_WINDOW
    if len(w) < need:
        return {"ready": False, "have": len(w), "need": need}
    w = w[-need:]
    observed = sum(w[TREND_WINDOW:]) / sum(w[:TREND_WINDOW])
    rng = random.Random(seed)
    ge = near = 0
    ratios = []
    for _ in range(n):
        x = w[:]
        rng.shuffle(x)
        r = sum(x[TREND_WINDOW:]) / sum(x[:TREND_WINDOW])
        ratios.append(r)
        ge += r >= observed
        near += abs(r - PHI) < 0.05
    ratios.sort()
    return {"ready": True, "n": n, "observed": observed,
            "shuffled_median": ratios[len(ratios) // 2],
            "frac_ge_observed": ge / n, "frac_near_phi": near / n}


# ───────────────────────── declined inputs ─────────────────────────

def record_declined(conn: sqlite3.Connection, input_text: str, reason: str, domain: str, source: str) -> None:
    with tx(conn):
        conn.execute("INSERT INTO declined_inputs (input, reason, domain, source) VALUES (?,?,?,?)",
                     (input_text, reason, domain, source))


def count_declined(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM declined_inputs").fetchone()[0]


def list_declined(conn: sqlite3.Connection, limit: int = 20) -> list:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM declined_inputs ORDER BY id DESC LIMIT ?", (limit,))]


# ───────────────────────── writing scars ─────────────────────────

def _insert_scar(conn, content, tension_index, generation, parent_chunk_id, parent_scar_ids,
                 source, domain, is_meta_scar, tension_anchor,
                 evidence_label=None, evidence_check=None) -> str:
    """Insert one v0.7 scar. Caller must already be inside a transaction."""
    scar_id = str(uuid.uuid4())
    # Max over ALL rows (archived too): sequence numbers are never reused after pruning.
    seq_id = conn.execute("SELECT COALESCE(MAX(seq_id), 0) + 1 FROM scars").fetchone()[0]
    conn.execute(
        "INSERT INTO scars (id, seq_id, content, tension_index, tension_anchor, weight, "
        "weight_version, generation, parent_chunk_id, source, domain, is_meta_scar, "
        "evidence_label, evidence_check) "
        "VALUES (?,?,?,?,?,?,2,?,?,?,?,?,?,?)",
        (scar_id, seq_id, content, tension_index, tension_anchor,
         compute_weight_v2(content, tension_index), generation, parent_chunk_id,
         source, domain, int(is_meta_scar), evidence_label, evidence_check))
    for pid in (parent_scar_ids or []):
        conn.execute("INSERT OR IGNORE INTO scar_parents VALUES (?,?)", (scar_id, pid))
    return scar_id


def add_scar(conn: sqlite3.Connection, content: str, tension_index: float,
             generation: int, parent_chunk_id: str = None, parent_scar_ids: list = None,
             source: str = "user", domain: str = "general", is_meta_scar: bool = False,
             tension_anchor: str = None, evidence_label: str = None,
             evidence_check: str = None) -> str:
    """Insert a v0.7 scar in its own transaction. Returns its id."""
    with tx(conn):
        return _insert_scar(conn, content, tension_index, generation, parent_chunk_id,
                            parent_scar_ids, source, domain, is_meta_scar, tension_anchor,
                            evidence_label, evidence_check)


def replace_with_meta(conn: sqlite3.Connection, cluster_ids: list, content: str,
                      tension_index: float, generation: int, domain: str,
                      tension_anchor: str = None) -> str:
    """
    Pruning, atomically: add the meta-scar, archive the cluster (kept in the table
    with archived = 1), and drop the cluster's connections. Returns the meta-scar id.
    """
    if not cluster_ids:
        raise ValueError("empty cluster")
    marks = ",".join("?" * len(cluster_ids))
    with tx(conn):
        meta_id = _insert_scar(conn, content, tension_index, generation, str(uuid.uuid4()),
                               cluster_ids, "pruning_meta", domain, True, tension_anchor)
        conn.execute(f"UPDATE scars SET archived = 1, compressed_into = ? WHERE id IN ({marks})",
                     [meta_id] + list(cluster_ids))
        conn.execute(f"DELETE FROM connections WHERE src IN ({marks}) OR dst IN ({marks})",
                     list(cluster_ids) * 2)
    return meta_id


# ───────────────────────── JSON -> SQLite ─────────────────────────

def _load_json_list(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def migrate_json_to_sqlite(db_path=DB_PATH, scars_path=SCARS_JSON,
                           lineage_path=LINEAGE_JSON, archive_path=ARCHIVE_JSON,
                           weight_version: int = 1, force: bool = False) -> dict:
    """
    Copy the JSON files into SQLite in ONE transaction (all or nothing).
    The JSON files are never modified or deleted.
    Also accepts a ledger exported by the prompt version (missing fields get defaults).
    """
    scars = _load_json_list(scars_path)
    archive = _load_json_list(archive_path)
    lineage = _load_json_list(lineage_path)

    conn = connect(db_path)
    init_db(conn)
    report = {"scars": 0, "archived": 0, "parents": 0, "connections": 0,
              "lineage": 0, "warnings": []}

    existing = conn.execute("SELECT COUNT(*) FROM scars").fetchone()[0]
    if existing and not force:
        conn.close()
        raise SystemExit(f"Database already has {existing} scars. "
                         f"Refusing to migrate (use --force to add anyway).")

    next_seq = [max([s.get("seq_id", 0) for s in scars] + [0]) + 1]

    def insert_scar(s: dict, archived: bool) -> str:
        sid = s.get("id") or str(uuid.uuid4())
        seq = s.get("seq_id")
        if not seq:
            seq = next_seq[0]
            next_seq[0] += 1
            report["warnings"].append(f"scar {sid[:8]} had no seq_id; assigned {seq}")
        cur = conn.execute(
            "INSERT OR IGNORE INTO scars (id, seq_id, content, tension_index, tension_anchor, "
            "weight, weight_version, generation, parent_chunk_id, source, domain, is_meta_scar, "
            "archived, compressed_into, evidence_label, evidence_check, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)",
            (sid, seq, s.get("content", ""), float(s.get("tension_index", 0.0)),
             s.get("tension_anchor"),
             float(s.get("weight", 0.0)), int(s.get("weight_version") or weight_version),
             int(s.get("generation", 1)),
             s.get("parent_chunk_id"), s.get("source", "user"), s.get("domain", "general"),
             int(bool(s.get("is_meta_scar", False))), int(archived),
             s.get("compressed_into"), s.get("evidence_label"), s.get("evidence_check")))
        if cur.rowcount == 0:
            report["warnings"].append(f"duplicate id {sid[:8]} skipped")
            return sid
        for pid in s.get("parent_scar_ids", []) or []:
            conn.execute("INSERT OR IGNORE INTO scar_parents VALUES (?,?)", (sid, pid))
            report["parents"] += 1
        return sid

    try:
        with tx(conn):
            active_ids = []
            for s in scars:
                active_ids.append(insert_scar(s, archived=False))
                report["scars"] += 1
            for s in archive:
                insert_scar(s, archived=True)
                report["archived"] += 1

            known = {r[0] for r in conn.execute("SELECT id FROM scars")}
            for s, sid in zip(scars, active_ids):
                for dst, c in (s.get("connections") or {}).items():
                    if not isinstance(c, dict):
                        report["warnings"].append(f"non-dict connection {sid[:8]}->{dst[:8]} skipped")
                        continue
                    if dst not in known:
                        report["warnings"].append(f"dangling connection {sid[:8]}->{dst[:8]} skipped")
                        continue
                    conn.execute(
                        "INSERT OR REPLACE INTO connections VALUES (?,?,?,?,?,?,?)",
                        (sid, dst, c.get("total", 0.0), c.get("similarity", 0.0),
                         c.get("recency", 0.0), c.get("lineage", 0.0),
                         c.get("co_activation", 0.0)))
                    report["connections"] += 1

            for row in lineage:
                conn.execute(
                    "INSERT INTO lineage (chunk_id, scar_id, chunk_preview, generation) "
                    "VALUES (?,?,?,?)",
                    (row.get("chunk_id", ""), row.get("scar_id", ""),
                     row.get("chunk_preview"), row.get("generation")))
                report["lineage"] += 1
            conn.execute("INSERT OR REPLACE INTO meta VALUES ('migrated_from_json', datetime('now'))")
    finally:
        conn.close()
    return report


# ───────────────────────── SQLite -> JSON ─────────────────────────

def export_json(out_path: str, db_path=DB_PATH, archived: bool = False,
                include_connections: bool = False) -> int:
    """Write scars in the same shape as annie_seed_scars.json. Returns the count."""
    conn = connect(db_path)
    out = []
    for r in conn.execute("SELECT * FROM scars WHERE archived = ? ORDER BY seq_id, rowid",
                          (int(archived),)):
        d = {
            "seq_id": r["seq_id"], "id": r["id"], "content": r["content"],
            "tension_index": r["tension_index"], "tension_anchor": r["tension_anchor"],
            "evidence_label": r["evidence_label"], "evidence_check": r["evidence_check"],
            "weight": r["weight"], "weight_version": r["weight_version"],
            "generation": r["generation"], "parent_chunk_id": r["parent_chunk_id"],
            "parent_scar_ids": [p[0] for p in conn.execute(
                "SELECT parent_id FROM scar_parents WHERE scar_id = ? ORDER BY rowid", (r["id"],))],
            "source": r["source"], "domain": r["domain"],
            "is_meta_scar": bool(r["is_meta_scar"]),
        }
        if archived:
            d["archived"] = True
            d["compressed_into"] = r["compressed_into"]
        if include_connections:
            d["connections"] = {c["dst"]: {k: c[k] for k in
                                           ("total", "similarity", "recency", "lineage", "co_activation")}
                                for c in conn.execute("SELECT * FROM connections WHERE src = ?", (r["id"],))}
        out.append(d)
    conn.close()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return len(out)


# ───────────────────────── verification ─────────────────────────

def verify(db_path=DB_PATH, scars_path=SCARS_JSON, archive_path=ARCHIVE_JSON) -> list:
    """Compare the database against the JSON files. Returns a list of problems (empty = OK)."""
    problems = []
    conn = connect(db_path)
    for label, path, flag in (("active", scars_path, 0), ("archived", archive_path, 1)):
        src = _load_json_list(path)
        got = conn.execute("SELECT COUNT(*) FROM scars WHERE archived = ?", (flag,)).fetchone()[0]
        if len(src) != got:
            problems.append(f"{label}: JSON has {len(src)}, database has {got}")
        for s in src:
            r = conn.execute("SELECT * FROM scars WHERE id = ?", (s.get("id"),)).fetchone()
            if r is None:
                problems.append(f"{label}: scar {str(s.get('id'))[:8]} missing from database")
                continue
            if r["content"] != s.get("content"):
                problems.append(f"{label}: content differs for {r['id'][:8]}")
            if abs(r["weight"] - float(s.get("weight", 0.0))) > 1e-9:
                problems.append(f"{label}: weight differs for {r['id'][:8]}")
            if abs(r["tension_index"] - float(s.get("tension_index", 0.0))) > 1e-9:
                problems.append(f"{label}: tension differs for {r['id'][:8]}")
            db_parents = {p[0] for p in conn.execute(
                "SELECT parent_id FROM scar_parents WHERE scar_id = ?", (r["id"],))}
            if db_parents != set(s.get("parent_scar_ids", []) or []):
                problems.append(f"{label}: parents differ for {r['id'][:8]}")
    conn.close()
    return problems


# ───────────────────────── command line ─────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(description="ANNIE_SEED SQLite tools")
    ap.add_argument("command", choices=["migrate", "verify", "export", "trend"])
    ap.add_argument("out", nargs="?", help="output path for export")
    ap.add_argument("--db", default=DB_PATH)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--weight-version", type=int, default=1, choices=[1, 2],
                    help="1 = original formula (default), 2 = v0.7 formula, for imported prompt ledgers")
    ap.add_argument("--archived", action="store_true", help="export archived scars instead of active")
    ap.add_argument("--connections", action="store_true", help="include connections in export")
    a = ap.parse_args(argv)

    if a.command == "migrate":
        rep = migrate_json_to_sqlite(db_path=a.db, weight_version=a.weight_version, force=a.force)
        print(f"Migrated: {rep['scars']} active, {rep['archived']} archived, "
              f"{rep['connections']} connections, {rep['lineage']} lineage rows.")
        for w in rep["warnings"]:
            print("  warning:", w)
        problems = verify(db_path=a.db)
        print("Verification:", "OK" if not problems else f"{len(problems)} problem(s)")
        for p in problems:
            print("  -", p)
        print("JSON files were not modified.")
    elif a.command == "verify":
        problems = verify(db_path=a.db)
        print("OK" if not problems else "\n".join(problems))
    elif a.command == "export":
        if not a.out:
            sys.exit("export needs an output path")
        n = export_json(a.out, db_path=a.db, archived=a.archived, include_connections=a.connections)
        print(f"Exported {n} scars to {a.out}")
    elif a.command == "trend":
        conn = connect(a.db)
        t = trend_readout(conn)
        conn.close()
        if not t["ready"]:
            print(f"[TREND] not enough scars (have {t['have']}, need {t['need']})")
        else:
            print(f"[TREND] recent/prior = {t['ratio']:.4f} | dist from 1.6180 = {t['dist_from_phi']:.4f}")
            print("One reading proves nothing; it only means something if it repeats across runs.")


if __name__ == "__main__":
    main()
