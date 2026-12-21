"""Sync every username occurrence to the current repository owner.

The workflow passes github.repository_owner as CURRENT_USERNAME.
The previous username is stored in .github/username.txt. When the
account username changes (and this profile repo is renamed to match),
the next run rewrites README, assets, scripts and workflows, then
the workflow commits the result automatically.
"""
import os
import re
from pathlib import Path

MARKER = Path(".github/username.txt")
TARGETS = [Path("README.md")]
TARGETS += sorted(Path("assets").glob("*.svg"))
TARGETS += sorted(Path("scripts").glob("*.py"))
TARGETS += sorted(Path(".github/workflows").glob("*.yml"))


def main() -> None:
    new = os.environ.get("CURRENT_USERNAME", "").strip()
    if not new:
        raise SystemExit("CURRENT_USERNAME is empty")
    old = MARKER.read_text(encoding="utf-8").strip() if MARKER.exists() else ""
    if not old or old == new:
        print(f"username unchanged: {new}")
        return
    changed = []
    for path in TARGETS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        updated = text.replace(old.upper(), new.upper())
        updated = re.sub(re.escape(old), new, updated)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed.append(str(path))
    MARKER.write_text(new + "\n", encoding="utf-8")
    print(f"username {old} -> {new}; updated: {', '.join(changed) or 'none'}")


if __name__ == "__main__":
    main()
