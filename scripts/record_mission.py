#!/usr/bin/env python3
"""Thin CLI: persist a provenance-outcome mission record via bond-utilities.

This is the integration point bond-api will call to record outcomes: it
writes a mission record with an input hash, schema version, and seed. All
logic lives in src/bond_utilities/mission_io.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from bond_utilities import (  # noqa: E402
    __version__,
    load_record,
    record_provenance_outcome,
    verify_provenance,
)
from bond_utilities.reporting import banner, print_kv  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Persist a BOND provenance-outcome mission record.")
    parser.add_argument("--mission-id", default=None, help="stable mission identifier")
    parser.add_argument("--codename", default=None, help="optional mission codename")
    parser.add_argument("--seed", type=str, default="20260804", help="reproducibility seed")
    # Default reads the live package version so this literal can never drift.
    parser.add_argument("--version", default=__version__, help="package/schema version")
    parser.add_argument("--payload", default="{}", help="JSON input payload, e.g. '{\"n\": 3}'")
    parser.add_argument("--out", required=True, help="destination file (.json or .yaml)")
    parser.add_argument("--fmt", choices=["json", "yaml"], default=None, help="record format")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="re-verify the persisted record's provenance and print the verdict",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="verify an existing record at --out without rewriting it",
    )
    args = parser.parse_args()

    if args.verify_only:
        record = load_record(Path(args.out))
        verified = verify_provenance(record)
        print(banner("MISSION RECORD VERIFIED"))
        print_kv(
            [
                ("path", str(Path(args.out).resolve())),
                ("mission_id", record["mission_id"]),
                ("provenance_verified", "true" if verified else "false"),
            ]
        )
        return 0 if verified else 1

    if args.mission_id is None:
        parser.error("--mission-id is required unless --verify-only is used")

    try:
        payload = json.loads(args.payload)
    except json.JSONDecodeError as exc:
        parser.error(f"--payload must be valid JSON: {exc.msg}")
    if not isinstance(payload, dict):
        parser.error("--payload must be a JSON object")
    record = record_provenance_outcome(
        mission_id=args.mission_id,
        seed=args.seed,
        version=args.version,
        input_payload=payload,
        outcome={},
        path=args.out,
        fmt=args.fmt,
        codename=args.codename,
    )
    print(banner("MISSION RECORD SAVED"))
    print_kv(
        [
            ("path", str(Path(args.out).resolve())),
            ("mission_id", record["mission_id"]),
            ("codename", record["codename"]),
            ("seed", record["seed"]),
            ("input_hash", record["provenance"]["input_hash"]),
            ("schema_version", record["provenance"]["schema_version"]),
        ]
    )
    if args.verify:
        persisted = load_record(Path(args.out))
        verified = verify_provenance(persisted)
        print_kv([("provenance_verified", "true" if verified else "false")])
        return 0 if verified else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
