from __future__ import annotations

import argparse
from pathlib import Path

from gazette.collect.liberation import collect_liberation


def main() -> None:
    parser = argparse.ArgumentParser(description="Collecter une source RSS")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/liberation.jsonl"),
    )

    arguments = parser.parse_args()
    count = collect_liberation(arguments.output)
    print(f"{count} items écrits dans {arguments.output}")


if __name__ == "__main__":
    main()