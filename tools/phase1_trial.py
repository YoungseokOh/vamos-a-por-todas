"""Replay curated Korean contest evidence and query a disposable Phase 1 database."""

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3


COMMON = (15, 13, 12, 12, 8, 7, 8)
BY_TYPE = {
    "model": (10, 8, 7),
    "idea": (10, 8, 7),
    "product": (10, 8, 7),
    "presentation": (10, 8, 7),
}
RUBRIC_VERSION = "0.1"


def assess(snapshot):
    """Apply eligibility before considering the curated score evidence."""
    if (snapshot.get("min_humans") or 0) >= 2 or snapshot.get("solo_allowed") is False:
        return {"eligibility": "INELIGIBLE", "decision": "DECLINE"}
    if snapshot.get("solo_allowed") is not True or snapshot.get("rules_checked") is not True:
        return {"eligibility": "NEEDS_VERIFICATION", "decision": "INVESTIGATE"}
    if snapshot["kind"] == "historical" or snapshot["status"] != "OPEN":
        return {"eligibility": "ELIGIBLE", "decision": "WATCH"}

    weights = COMMON + BY_TYPE[snapshot["type"]]
    ratings = snapshot.get("ratings", [None] * len(weights))
    if len(ratings) != len(weights) or any(
        rating is not None and (type(rating) is not int or not 0 <= rating <= 5)
        for rating in ratings
    ):
        raise ValueError("ratings must contain ten values between 0 and 5, or null")
    known = sum(weight * rating for weight, rating in zip(weights, ratings) if rating is not None)
    if None in ratings:
        unscored = sum(weight for weight, rating in zip(weights, ratings) if rating is None)
        return {
            "eligibility": "ELIGIBLE",
            "evaluation": "INSUFFICIENT_EVIDENCE",
            "score_range": [known / 5, known / 5 + unscored],
            "rubric_version": RUBRIC_VERSION,
            "decision": "INVESTIGATE",
        }

    score = known / 5
    grade = next(label for threshold, label in ((90, "S"), (80, "A"), (70, "B"), (60, "C"), (0, "D"))
                 if score >= threshold)
    return {
        "eligibility": "ELIGIBLE", "evaluation": "SCORED", "score": score, "grade": grade,
        "rubric_version": RUBRIC_VERSION,
        "decision": "PURSUE" if score >= 80 else "HOLD",
    }


def open_database(path, *, read_only=False):
    if read_only:
        return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    database = sqlite3.connect(path)
    database.execute("PRAGMA foreign_keys = ON")
    database.executescript("""
        CREATE TABLE IF NOT EXISTS snapshots (
            competition_id TEXT NOT NULL,
            revision INTEGER NOT NULL,
            payload TEXT NOT NULL,
            PRIMARY KEY (competition_id, revision)
        );
        CREATE TABLE IF NOT EXISTS evidence (
            competition_id TEXT NOT NULL,
            revision INTEGER NOT NULL,
            url TEXT NOT NULL,
            PRIMARY KEY (competition_id, revision, url),
            FOREIGN KEY (competition_id, revision) REFERENCES snapshots
        );
    """)
    return database


def replay(database, entries):
    with database:
        for entry in entries:
            key = (entry["competition_id"], entry["revision"])
            if type(key[1]) is not int or key[1] < 1:
                raise ValueError("revision must be a positive integer")
            snapshot = {field: value for field, value in entry.items() if field != "url"}
            payload = json.dumps({"snapshot": snapshot, "outcome": assess(snapshot)},
                                 ensure_ascii=False, sort_keys=True)
            database.execute("INSERT OR IGNORE INTO snapshots VALUES (?, ?, ?)", (*key, payload))
            stored, = database.execute(
                "SELECT payload FROM snapshots WHERE competition_id = ? AND revision = ?", key
            ).fetchone()
            if stored != payload:
                raise ValueError(f"conflicting content for {key}; supply a new revision")
            database.execute("INSERT OR IGNORE INTO evidence VALUES (?, ?, ?)", (*key, entry["url"]))


def head_view(database):
    rows = database.execute("""
        SELECT snapshot.payload
        FROM snapshots AS snapshot
        JOIN (
            SELECT competition_id, MAX(revision) AS revision
            FROM snapshots GROUP BY competition_id
        ) AS latest USING (competition_id, revision)
        ORDER BY snapshot.competition_id
    """)
    candidates = [json.loads(payload) for payload, in rows]
    for item in candidates:
        snapshot = item["snapshot"]
        item["evidence_urls"] = [
            url for url, in database.execute(
                "SELECT url FROM evidence WHERE competition_id = ? AND revision = ? ORDER BY url",
                (snapshot["competition_id"], snapshot["revision"]),
            )
        ]
    snapshot_count, = database.execute("SELECT COUNT(*) FROM snapshots").fetchone()
    return {
        "scope": "phase1_trial",
        "candidates": candidates,
        "counts": {
            "candidates": len(candidates),
            "revisions": snapshot_count,
            "eligibility": dict(Counter(x["outcome"]["eligibility"] for x in candidates)),
            "evaluated": sum(x["outcome"].get("evaluation") == "SCORED" for x in candidates),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show")
    load = commands.add_parser("replay")
    load.add_argument("fixture", type=Path)
    args = parser.parse_args()
    if args.command == "show" and not args.db.is_file():
        parser.error("replay a fixture first")
    try:
        with closing(open_database(args.db, read_only=args.command == "show")) as database:
            if args.command == "replay":
                replay(database, json.loads(args.fixture.read_text(encoding="utf-8")))
            database.execute("BEGIN")
            print(json.dumps(head_view(database), ensure_ascii=False, indent=2))
    except (KeyError, TypeError, ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
