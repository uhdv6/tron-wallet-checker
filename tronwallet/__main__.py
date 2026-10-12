"""Command-line interface for the offline wallet checker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .core import scan_wallets


def _load_records(path: Path) -> List[Dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        return [raw]
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict)]
    raise ValueError("input must be a JSON object or array of objects")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tron-wallet-checker",
        description="Offline Tron wallet balance, asset, and risk scanner.",
    )
    parser.add_argument("input", nargs="?", help="JSON file with wallet records (default: stdin)")
    parser.add_argument("--prices", help="JSON file mapping asset symbols to USD prices")
    parser.add_argument("--allowlist", nargs="*", default=[], help="Addresses treated as trusted")
    parser.add_argument("--denylist", nargs="*", default=[], help="Addresses flagged as high risk")
    parser.add_argument("--min-trx", type=float, default=1.0, help="Low-balance threshold in TRX")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.input:
        records = _load_records(Path(args.input))
    else:
        records = _load_records_from_stream(sys.stdin.read())
    prices: Optional[Dict[str, Any]] = None
    if args.prices:
        prices = json.loads(Path(args.prices).read_text(encoding="utf-8"))
    reports = scan_wallets(
        records,
        prices=prices,
        allowlist=args.allowlist,
        denylist=args.denylist,
        min_trx=args.min_trx,
    )
    payload = [report.to_dict() for report in reports]
    indent = 2 if args.pretty else None
    print(json.dumps(payload, indent=indent, sort_keys=False))
    return 0


def _load_records_from_stream(text: str) -> List[Dict[str, Any]]:
    raw = json.loads(text)
    if isinstance(raw, dict):
        return [raw]
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict)]
    raise ValueError("input must be a JSON object or array of objects")


if __name__ == "__main__":
    raise SystemExit(main())
