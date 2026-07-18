#!/usr/bin/env python3
"""Collect syntax-level repository evidence without judging readiness."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlparse

MARKDOWN_IMAGE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<target>[^)]+)\)")
MARKDOWN_LINK = re.compile(r"(?<!!)\[(?P<label>[^\]]+)\]\((?P<target>[^)]+)\)")
MARKDOWN_LINKED_IMAGE = re.compile(
    r"\[!\[(?P<alt>[^\]]*)\]\((?P<image>[^)]+)\)\]\((?P<target>[^)]+)\)"
)
HTML_IMAGE = re.compile(r"<img\b(?P<attrs>[^>]*)>", re.IGNORECASE)
HTML_LINK = re.compile(r"<a\b(?P<attrs>[^>]*)>", re.IGNORECASE)
ATTRIBUTE = re.compile(
    r"(?P<name>src|href|alt)\s*=\s*(?P<quote>['\"])(?P<value>.*?)(?P=quote)",
    re.IGNORECASE,
)

COMMUNITY_NAMES = {"CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "GOVERNANCE.md"}
SECURITY_NAMES = {"SECURITY.md"}
SUPPORT_NAMES = {"SUPPORT.md"}
CHANGELOG_NAMES = {"CHANGELOG.md", "CHANGES.md", "HISTORY.md"}
MANIFEST_NAMES = {
    "package.json",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "composer.json",
    "pom.xml",
    "build.gradle",
}


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _root_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted((path for path in root.iterdir() if path.is_file()), key=str)


def _named_files(root: Path, names: set[str]) -> list[str]:
    wanted = {name.casefold() for name in names}
    candidates = _root_files(root)
    github = root / ".github"
    if github.is_dir():
        candidates.extend(path for path in github.iterdir() if path.is_file())
    return sorted(
        _relative(path, root) for path in candidates if path.name.casefold() in wanted
    )


def _readme(root: Path) -> Path | None:
    candidates = [
        path
        for path in _root_files(root)
        if path.name.casefold().startswith("readme")
        and path.suffix.casefold() in {".md", ".markdown", ".rst", ".txt"}
    ]
    return candidates[0] if candidates else None


def _clean_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")]
    return target.split(maxsplit=1)[0]


def _without_fenced_code(text: str) -> str:
    """Mask fenced code so examples do not become repository surface facts."""
    output: list[str] = []
    fence_character: str | None = None
    fence_length = 0
    for line in text.splitlines(keepends=True):
        match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        token = match.group(1) if match else ""
        if fence_character is None and token:
            fence_character = token[0]
            fence_length = len(token)
            output.append("\n" if line.endswith("\n") else "")
            continue
        if fence_character is not None:
            if token.startswith(fence_character) and len(token) >= fence_length:
                fence_character = None
                fence_length = 0
            output.append("\n" if line.endswith("\n") else "")
            continue
        output.append(line)
    return "".join(output)


def _attributes(raw: str) -> dict[str, str]:
    return {
        match.group("name").casefold(): match.group("value")
        for match in ATTRIBUTE.finditer(raw)
    }


def _extract_surface(text: str) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    linked_images = list(MARKDOWN_LINKED_IMAGE.finditer(text))
    images = [
        {"alt": match.group("alt"), "target": _clean_target(match.group("image"))}
        for match in linked_images
    ]
    links = [
        {"label": match.group("alt"), "target": _clean_target(match.group("target"))}
        for match in linked_images
    ]
    remainder = MARKDOWN_LINKED_IMAGE.sub(
        lambda match: " " * len(match.group(0)), text
    )
    images.extend(
        {"alt": match.group("alt"), "target": _clean_target(match.group("target"))}
        for match in MARKDOWN_IMAGE.finditer(remainder)
    )
    links.extend(
        {
            "label": match.group("label"),
            "target": _clean_target(match.group("target")),
        }
        for match in MARKDOWN_LINK.finditer(remainder)
    )
    for match in HTML_IMAGE.finditer(remainder):
        attrs = _attributes(match.group("attrs"))
        if attrs.get("src"):
            images.append({"alt": attrs.get("alt", ""), "target": attrs["src"]})
    for match in HTML_LINK.finditer(remainder):
        attrs = _attributes(match.group("attrs"))
        if attrs.get("href"):
            links.append({"label": "", "target": attrs["href"]})
    return images, links


def _is_remote(target: str) -> bool:
    return urlparse(target).scheme.casefold() in {"http", "https", "data", "mailto"}


def _missing_local_assets(root: Path, readme: Path, images: list[dict[str, str]]) -> list[str]:
    missing: list[str] = []
    for image in images:
        target = image["target"]
        if not target or target.startswith(("#", "/")) or _is_remote(target):
            continue
        path = readme.parent / unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path.exists():
            missing.append(target)
    return sorted(set(missing))


def _revision(root: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def collect(root: Path) -> dict[str, object]:
    """Return local facts. Agents interpret them against the review contract."""
    root = root.resolve()
    readme = _readme(root)
    text = readme.read_text(encoding="utf-8", errors="replace") if readme else ""
    surface_text = _without_fenced_code(text)
    images, links = _extract_surface(surface_text)
    badges = [
        image
        for image in images
        if "shields.io" in image["target"].casefold()
        or "badge.svg" in image["target"].casefold()
    ]
    demo_links = [
        link
        for link in links
        if any(
            word in f"{link['label']} {link['target']}".casefold()
            for word in ("demo", "playground")
        )
    ]
    graph_media = [
        image
        for image in images
        if any(
            word in f"{image['alt']} {image['target']}".casefold()
            for word in ("graph", "chart", "benchmark", "star-history")
        )
    ]
    workflow_dir = root / ".github" / "workflows"
    workflows = (
        sorted(
            _relative(path, root)
            for path in workflow_dir.iterdir()
            if path.is_file() and path.suffix.casefold() in {".yml", ".yaml"}
        )
        if workflow_dir.is_dir()
        else []
    )
    license_files = _named_files(root, {"LICENSE", "LICENSE.md", "COPYING"})
    missing_surfaces: list[str] = []
    if readme is None:
        missing_surfaces.append("README")
    if not license_files:
        missing_surfaces.append("LICENSE")

    return {
        "root": str(root),
        "revision": _revision(root),
        "readme": _relative(readme, root) if readme else None,
        "license_files": license_files,
        "community_files": _named_files(root, COMMUNITY_NAMES),
        "security_files": _named_files(root, SECURITY_NAMES),
        "support_files": _named_files(root, SUPPORT_NAMES),
        "changelog_files": _named_files(root, CHANGELOG_NAMES),
        "manifests": _named_files(root, MANIFEST_NAMES),
        "workflow_files": workflows,
        "headings": [
            {"level": len(match.group(1)), "text": match.group(2).strip()}
            for match in re.finditer(
                r"^(#{1,6})\s+(.+?)\s*$", surface_text, re.MULTILINE
            )
        ],
        "links": links,
        "images": images,
        "badges": badges,
        "demo_links": demo_links,
        "graph_media": graph_media,
        "images_missing_alt": [image for image in images if not image["alt"].strip()],
        "missing_local_assets": (
            _missing_local_assets(root, readme, images) if readme else []
        ),
        "missing_surfaces": missing_surfaces,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(collect(args.root), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
