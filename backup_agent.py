#!/usr/bin/env python3
"""Bounded homelab backup agent with dry-run planning and rollback journal."""
import argparse
import json
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    args = parser.parse_args(argv)
    try:
        raw = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: cannot read manifest: {exc}")
    if not isinstance(raw, dict):
        raise SystemExit("error: manifest must be a JSON object")
    print(f"manifest job={raw.get('job', 'unnamed')} sources={len(raw.get('sources', []))} store={raw.get('store')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
