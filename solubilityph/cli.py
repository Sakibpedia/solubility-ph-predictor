"""Windows/Linux CLI for solubility-ph-predictor."""

from __future__ import annotations

import argparse
import json

from .core import analyze


def main() -> None:
    parser = argparse.ArgumentParser(description="solubility-ph-predictor — S M Nazmuz Sakib")
    parser.add_argument("--json", dest="json_path", help="Write JSON output to this path")
    parser.add_argument("--demo", action="store_true", help="Run the built-in demonstration")
    args = parser.parse_args()
    result = analyze()
    text = json.dumps(result, indent=2, default=str)
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as handle:
            handle.write(text)
    print(text)


if __name__ == "__main__":
    main()
