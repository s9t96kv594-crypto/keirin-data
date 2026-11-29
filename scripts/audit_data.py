#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only audit for monthly keirin CSV files.

Checks structure, duplicate race/rider keys both within and across files,
exactly repairable prefecture splits, and rank/payout completeness.
Original CSV files are never modified.
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from data_cleaning import repair_player_prefecture

DATA_DIR = Path("keirin_data")
OUT = DATA_DIR / "audit_report.json"
REQUIRED = ("race_id", "date", "race_no", "banum", "player_name", "pref")
RESULT_FIELDS = ("rank", "san_ren_tan")


def nonblank(value):
    return str(value).strip().lower() not in ("", "nan", "none", "null")


def numeric_rank(value):
    return bool(re.fullmatch(r"\d+", str(value).strip()))


def audit_file(path: Path, global_pairs: dict, global_races: dict) -> dict:
    report = {
        "file": path.name,
        "bytes": path.stat().st_size,
        "header_columns": 0,
        "rows": 0,
        "malformed_width_rows": 0,
        "malformed_examples": [],
        "missing_required": Counter(),
        "duplicate_race_rider_rows_within_file": 0,
        "duplicate_race_rider_rows_across_files": 0,
        "unique_races": 0,
        "rank_populated_rows": 0,
        "rank_numeric_rows": 0,
        "trifecta_populated_rows": 0,
        "repairable_pref_rows": 0,
        "suspicious_pref_rows": 0,
        "suspicious_pref_examples": [],
        "parse_errors": 0,
    }
    local_pairs = set()
    local_races = {}

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                report["parse_errors"] += 1
                return report

            report["header_columns"] = len(header)
            idx = {name.strip(): i for i, name in enumerate(header)}
            for field in REQUIRED + RESULT_FIELDS:
                if field not in idx:
                    report.setdefault("missing_columns", []).append(field)

            for line_no, row in enumerate(reader, start=2):
                if not row:
                    continue
                report["rows"] += 1
                if len(row) != len(header):
                    report["malformed_width_rows"] += 1
                    if len(report["malformed_examples"]) < 8:
                        report["malformed_examples"].append({
                            "line": line_no,
                            "expected_columns": len(header),
                            "actual_columns": len(row),
                            "sample": row[:min(8, len(row))],
                        })
                    continue

                for field in REQUIRED:
                    i = idx.get(field)
                    if i is None or not nonblank(row[i]):
                        report["missing_required"][field] += 1

                def get(field):
                    i = idx.get(field)
                    return row[i].strip() if i is not None else ""

                race_id = get("race_id")
                banum = get("banum")
                rank = get("rank")
                payout = get("san_ren_tan")

                if race_id:
                    local = local_races.setdefault(race_id, {
                        "rows": 0, "rank_present": 0,
                        "rank_numeric": 0, "payout_present": 0,
                    })
                    local["rows"] += 1
                    if nonblank(rank):
                        local["rank_present"] += 1
                        report["rank_populated_rows"] += 1
                    if numeric_rank(rank):
                        local["rank_numeric"] += 1
                        report["rank_numeric_rows"] += 1
                    if nonblank(payout):
                        local["payout_present"] += 1
                        report["trifecta_populated_rows"] += 1

                    gr = global_races.setdefault(race_id, {
                        "rows": 0, "rank_present": 0,
                        "rank_numeric": 0, "payout_present": 0,
                        "files": set(),
                    })
                    gr["rows"] += 1
                    gr["files"].add(path.name)
                    if nonblank(rank):
                        gr["rank_present"] += 1
                    if numeric_rank(rank):
                        gr["rank_numeric"] += 1
                    if nonblank(payout):
                        gr["payout_present"] += 1

                if race_id and banum:
                    pair = (race_id, banum)
                    if pair in local_pairs:
                        report["duplicate_race_rider_rows_within_file"] += 1
                    else:
                        local_pairs.add(pair)
                    if pair in global_pairs and global_pairs[pair] != path.name:
                        report["duplicate_race_rider_rows_across_files"] += 1
                    else:
                        global_pairs[pair] = path.name

                pref = get("pref")
                player_name = get("player_name")
                if pref and not (2 <= len(pref) <= 4):
                    _, _, repairable = repair_player_prefecture(player_name, pref)
                    if repairable:
                        report["repairable_pref_rows"] += 1
                    else:
                        report["suspicious_pref_rows"] += 1
                        if len(report["suspicious_pref_examples"]) < 8:
                            report["suspicious_pref_examples"].append({
                                "line": line_no,
                                "banum": banum,
                                "player_name": player_name,
                                "pref": pref,
                            })
    except Exception:
        report["parse_errors"] += 1
        raise

    report["unique_races"] = len(local_races)
    complete = sum(1 for r in local_races.values()
                   if r["rows"] > 0 and r["rank_numeric"] == r["rows"])
    report["complete_numeric_rank_races"] = complete
    report["incomplete_numeric_rank_races"] = len(local_races) - complete
    report["races_with_trifecta_payout"] = sum(
        1 for r in local_races.values() if r["payout_present"] > 0
    )
    report["rank_populated_ratio"] = (
        report["rank_populated_rows"] / report["rows"] if report["rows"] else 0.0
    )
    report["rank_numeric_ratio"] = (
        report["rank_numeric_rows"] / report["rows"] if report["rows"] else 0.0
    )
    report["trifecta_populated_ratio"] = (
        report["trifecta_populated_rows"] / report["rows"] if report["rows"] else 0.0
    )
    report["missing_required"] = dict(report["missing_required"])
    report["result_fields_present"] = {
        field: field in idx for field in RESULT_FIELDS
    }
    report["structurally_clean"] = (
        report["malformed_width_rows"] == 0
        and all(field in idx for field in REQUIRED)
        and report["parse_errors"] == 0
    )
    return report


def main():
    files = sorted(
        p for p in DATA_DIR.glob("*_keirin.csv")
        if p.is_file() and "sample" not in p.name
    )
    global_pairs = {}
    global_races = {}
    results = [audit_file(p, global_pairs, global_races) for p in files]

    total_rows = sum(r["rows"] for r in results)
    total_rank = sum(r["rank_populated_rows"] for r in results)
    total_numeric = sum(r["rank_numeric_rows"] for r in results)
    total_payout = sum(r["trifecta_populated_rows"] for r in results)
    cross_file_race_ids = sum(1 for r in global_races.values() if len(r["files"]) > 1)
    fully_ranked = sum(
        1 for r in global_races.values()
        if r["rows"] > 0 and r["rank_numeric"] == r["rows"]
    )
    payout_races = sum(
        1 for r in global_races.values() if r["payout_present"] > 0
    )

    summary = {
        "audit_version": 2,
        "files_found": len(files),
        "files_structurally_clean": sum(1 for r in results if r["structurally_clean"]),
        "files_with_malformed_rows": sum(1 for r in results if r["malformed_width_rows"] > 0),
        "total_rows": total_rows,
        "total_malformed_width_rows": sum(r["malformed_width_rows"] for r in results),
        "duplicate_race_rider_rows_within_files": sum(
            r["duplicate_race_rider_rows_within_file"] for r in results
        ),
        "duplicate_race_rider_rows_across_files": sum(
            r["duplicate_race_rider_rows_across_files"] for r in results
        ),
        "race_ids_present_in_multiple_files": cross_file_race_ids,
        "total_unique_races_across_files": len(global_races),
        "rank_populated_rows": total_rank,
        "rank_numeric_rows": total_numeric,
        "trifecta_populated_rows": total_payout,
        "rank_populated_ratio": total_rank / total_rows if total_rows else 0.0,
        "rank_numeric_ratio": total_numeric / total_rows if total_rows else 0.0,
        "trifecta_populated_ratio": total_payout / total_rows if total_rows else 0.0,
        "fully_numeric_rank_races": fully_ranked,
        "incomplete_numeric_rank_races": len(global_races) - fully_ranked,
        "races_with_trifecta_payout": payout_races,
        "total_repairable_pref_rows": sum(r["repairable_pref_rows"] for r in results),
        "total_suspicious_pref_rows": sum(r["suspicious_pref_rows"] for r in results),
        "months_below_95pct_numeric_rank_coverage": [
            r["file"] for r in results if r["rank_numeric_ratio"] < 0.95
        ],
        "files": results,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "files"},
                     ensure_ascii=False, indent=2))
    print(f"Detailed report: {OUT}")


if __name__ == "__main__":
    main()
