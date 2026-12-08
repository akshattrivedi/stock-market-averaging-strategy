"""Output helpers shared by the command-line scripts."""

from __future__ import annotations

import csv


def write_csv(path: str, rows: list[dict]) -> None:
    """Write dict rows to CSV, using the union of keys across all rows as columns."""
    if not rows:
        open(path, "w").close()
        return
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
