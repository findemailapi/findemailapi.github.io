"""Python 3.9+. Run: python3 check.py domains.json"""
import json
import re
import sys
from pathlib import Path

LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def normalize(domain):
    """Accept an ASCII domain from an email parser. Convert IDNs upstream."""
    if not isinstance(domain, str) or not domain.isascii():
        return None
    key = domain.strip().lower().removesuffix(".")
    parts = key.split(".")
    if len(key) > 253 or len(parts) < 2 or not all(map(LABEL.fullmatch, parts)):
        return None
    return key if parts[-1].isalpha() and len(parts[-1]) >= 2 else None


def load(path):
    try:
        rows = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(rows, list) or not rows:
        return None
    if any(not isinstance(row, str) or normalize(row) != row for row in rows):
        return None
    return frozenset(rows)


def check(domain, snapshot):
    key = normalize(domain)
    if not key or not snapshot:
        return "unknown"
    return "listed" if key in snapshot else "unlisted"


if __name__ == "__main__":
    snapshot = load(sys.argv[1])
    if not snapshot:
        sys.exit("Snapshot unavailable or invalid. Keep the last good copy.")
    test = {"trial.example"}
    assert check("TRIAL.EXAMPLE.", test) == "listed"
    assert check("nottrial.example", test) == "unlisted"
    assert check("shop.trial.example", test) == "unlisted"
    assert check("name@trial.example", test) == "unknown"
    assert check("trial.example", None) == "unknown"
    assert all(check(domain, snapshot) == "listed" for domain in snapshot)
    print(f"Checked {len(snapshot)} records and 5 edge cases.")
