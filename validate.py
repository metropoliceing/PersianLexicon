"""Validate dictionary files and stream the exact records checked."""
import json
from pathlib import Path
import sys


def iter_entries(root):
    seen = set()
    files = sorted(Path(root).rglob("*.jsonl"))
    if not files:
        raise ValueError("No JSONL files")
    for file in files:
        with file.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                where = f"{file}:{number}"
                try:
                    row = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{where}: {exc.msg}") from exc
                if not isinstance(row, dict):
                    raise ValueError(f"{where}: expected object")
                for key in ("id", "domain", "canonical", "source", "review_status"):
                    if not isinstance(row.get(key), str) or not row[key].strip():
                        raise ValueError(f"{where}: invalid {key}")
                if row["id"] in seen:
                    raise ValueError(f"{where}: duplicate ID {row['id']}")
                seen.add(row["id"])
                aliases = row.get("aliases")
                if not isinstance(aliases, list) or any(
                    not isinstance(a, str) or not a.strip() for a in aliases
                ):
                    raise ValueError(f"{where}: invalid aliases")
                if row["review_status"] not in ("pending", "approved"):
                    raise ValueError(f"{where}: invalid status")
                yield row
    if not seen:
        raise ValueError("No entries")


def validate(root):
    return sum(1 for _ in iter_entries(root))


if __name__ == "__main__":
    print(f"Validated {validate(sys.argv[1] if len(sys.argv)>1 else 'data')} entries")
