#!/usr/bin/env python3
"""Create private, target-bound context for an oss-ready review."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path


def _git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def _github_slug(remote: str) -> str | None:
    match = re.match(
        r"^(?:git@github\.com:|ssh://git@github\.com/|https?://github\.com/)"
        r"(?P<owner>[^/]+)/(?P<repo>[^/#]+?)(?:\.git)?/?$",
        remote,
        re.IGNORECASE,
    )
    if not match:
        return None
    return f"{match.group('owner')}/{match.group('repo')}".lower()


def _content_revision(root: Path) -> str:
    head = _git(root, "rev-parse", "HEAD") or "UNCOMMITTED"
    status = _git(root, "status", "--porcelain=v1", "--untracked-files=all")
    if not status:
        return head
    digest = hashlib.sha256()
    diff = subprocess.run(
        ["git", "-C", str(root), "diff", "--binary", "HEAD", "--", "."],
        check=False,
        capture_output=True,
    )
    digest.update(diff.stdout)
    untracked = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard", "-z"],
        check=True,
        capture_output=True,
    ).stdout.split(b"\0")
    for raw_path in sorted(path for path in untracked if path):
        digest.update(b"\0path\0" + raw_path + b"\0")
        path = root / os.fsdecode(raw_path)
        if path.is_symlink():
            digest.update(b"symlink\0" + os.fsencode(os.readlink(path)))
        elif path.is_file():
            digest.update(path.read_bytes())
    return f"{head}+dirty:{digest.hexdigest()[:12]}"


def resolve_target(root: Path) -> dict[str, str]:
    """Resolve one stable repository target without contacting the network."""
    root = root.resolve()
    remote = _git(root, "remote", "get-url", "origin") or ""
    github_slug = _github_slug(remote)
    slug = github_slug or f"local/{root.name.lower()}"
    revision = _content_revision(root)
    public_url = f"https://github.com/{github_slug}" if github_slug else ""
    return {
        "root": str(root),
        "slug": slug,
        "public_url": public_url,
        "revision": revision,
    }


def initial_brief(target: dict[str, str]) -> str:
    """Return an intentionally unconfirmed brief; never invent strategy."""
    return f"""# OSS-Ready Brief

- Target: {target['slug']}
- Public URL: {target['public_url'] or 'UNCONFIRMED'}
- Revision at initialization: {target['revision']}
- Confirmation status: UNCONFIRMED

## Primary audience

UNCONFIRMED

## Category and positioning

UNCONFIRMED

## Core promise

UNCONFIRMED

## Canonical first-value event

UNCONFIRMED

## Expected time to first value

UNCONFIRMED

## Supported environment

UNCONFIRMED

## Primary conversion

UNCONFIRMED

## Available proof

UNCONFIRMED

## Contribution and support posture

UNCONFIRMED

## Anti-references and constraints

UNCONFIRMED
"""


def ensure_local_exclude(root: Path) -> None:
    """Keep private oss-ready state out of the repository index."""
    git_path = _git(root, "rev-parse", "--git-path", "info/exclude")
    if not git_path:
        raise ValueError(f"not a Git repository: {root}")
    exclude = Path(git_path)
    if not exclude.is_absolute():
        exclude = root / exclude
    exclude.parent.mkdir(parents=True, exist_ok=True)
    current = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
    if ".oss-ready/" in {line.strip() for line in current.splitlines()}:
        return
    separator = "" if not current or current.endswith("\n") else "\n"
    with exclude.open("a", encoding="utf-8") as handle:
        handle.write(f"{separator}.oss-ready/\n")


def init_context(root: Path) -> dict[str, str]:
    """Create a mode-0600 private brief without overwriting prior context."""
    root = root.resolve()
    ensure_local_exclude(root)
    target = resolve_target(root)
    brief = root / ".oss-ready" / "BRIEF.md"
    brief.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = os.open(brief, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(initial_brief(target))
    except BaseException:
        brief.unlink(missing_ok=True)
        raise
    return {**target, "brief": str(brief)}


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("root", type=Path)
    args = parser.parse_args()

    if args.command == "init":
        print(json.dumps(init_context(args.root), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
