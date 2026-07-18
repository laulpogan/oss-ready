#!/usr/bin/env python3
"""Persist ordered, target-safe oss-ready critique phases."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType
from typing import Any

LAUNCH_GATES = {"READY", "BLOCKED"}
EVIDENCE_STATES = {"VERIFIED", "UNVERIFIED", "DEGRADED", "NOT_APPLICABLE"}
CAPABILITY_STATES = {"available", "unavailable", "degraded", "declined"}
REQUIRED_CAPABILITIES = {
    "fresh_context",
    "browser",
    "anonymous_network",
    "github_surface",
    "package_registry",
    "clean_room_execution",
}
REQUIRED_GATES = {
    "confirmed_strategy",
    "public_comprehension",
    "clean_install",
    "first_value",
    "public_surfaces",
    "trust_posture",
    "claim_proof",
    "zero_p0",
}


class TransitionError(RuntimeError):
    """Raised when critique phases are attempted out of order."""


def _context_module() -> ModuleType:
    path = Path(__file__).with_name("context.py")
    spec = importlib.util.spec_from_file_location("oss_ready_context", path)
    if not spec or not spec.loader:
        raise RuntimeError(f"cannot load context helper: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace(
        "+00:00", "Z"
    )


def _run_stamp() -> str:
    return _now().replace(":", "-").replace(".", "-")


def _target_key(slug: str) -> str:
    return slug.replace("/", "--")


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temp = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise


def _write_sealed(path: Path, payload: dict[str, Any]) -> str:
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    _atomic_json(path, payload)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _assert_safe_run(run: Path) -> Path:
    run = Path(run)
    if run.is_symlink() or not run.is_dir():
        raise ValueError(f"unsafe critique run: {run}")
    return run.resolve()


def _load_state(run: Path) -> tuple[Path, dict[str, Any]]:
    run = _assert_safe_run(run)
    state_path = run / "state.json"
    if state_path.is_symlink():
        raise ValueError(f"unsafe state file: {state_path}")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    root = Path(state["target"]["root"]).resolve()
    current = _context_module().resolve_target(root)
    if current["slug"] != state["target"]["slug"]:
        raise ValueError("critique target no longer matches stored target")
    if current["revision"] != state["target"]["revision"]:
        raise ValueError("critique target content changed since the run started")
    expected_parent = root / ".oss-ready" / "critique" / _target_key(current["slug"])
    if run.parent != expected_parent.resolve():
        raise ValueError("critique run is outside its target snapshot directory")
    for name, metadata in state.get("artifacts", {}).items():
        artifact = run / name
        if artifact.is_symlink() or not artifact.is_file():
            raise ValueError(f"missing or unsafe sealed artifact: {artifact}")
        actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
        if actual != metadata.get("sha256"):
            raise ValueError(f"sealed artifact hash mismatch: {artifact}")
    return run, state


def _transition(
    run: Path,
    expected: str,
    next_state: str,
    artifact_name: str,
    payload: dict[str, Any],
) -> Path:
    run, state = _load_state(run)
    if state["state"] != expected:
        raise TransitionError(f"expected {expected}; found {state['state']}")
    artifact = run / artifact_name
    digest = _write_sealed(artifact, payload)
    state["artifacts"][artifact_name] = {"sha256": digest, "sealed_at": _now()}
    state["state"] = next_state
    state["updated_at"] = _now()
    _atomic_json(run / "state.json", state)
    return artifact


def start(root: Path, capabilities: dict[str, str]) -> Path:
    """Start a critique bound to one resolved repository target and revision."""
    root = Path(root).resolve()
    invalid = {
        name: state for name, state in capabilities.items() if state not in CAPABILITY_STATES
    }
    if invalid:
        raise ValueError(f"invalid capability states: {invalid}")
    missing = REQUIRED_CAPABILITIES - capabilities.keys()
    if missing:
        raise ValueError(f"missing capability provenance: {sorted(missing)}")
    context = _context_module()
    context.ensure_local_exclude(root)
    target = context.resolve_target(root)
    target_dir = root / ".oss-ready" / "critique" / _target_key(target["slug"])
    target_dir.mkdir(parents=True, exist_ok=True)
    if target_dir.is_symlink():
        raise ValueError(f"unsafe target snapshot directory: {target_dir}")
    run = target_dir / _run_stamp()
    run.mkdir(mode=0o700)
    created = _now()
    _atomic_json(
        run / "state.json",
        {
            "schema_version": 1,
            "state": "awaiting_a",
            "created_at": created,
            "updated_at": created,
            "target": target,
            "capabilities": dict(sorted(capabilities.items())),
            "artifacts": {},
        },
    )
    return run


def seal_a(run: Path, assessment: dict[str, Any]) -> Path:
    """Seal the public-only visitor assessment before Critique B exists."""
    return _transition(
        run, "awaiting_a", "awaiting_b", "assessment-a.json", assessment
    )


def record_b(run: Path, assessment: dict[str, Any]) -> Path:
    """Record deterministic and rendered evidence only after A is sealed."""
    return _transition(
        run,
        "awaiting_b",
        "awaiting_synthesis",
        "assessment-b.json",
        assessment,
    )


def _contains_score(value: Any) -> bool:
    if isinstance(value, dict):
        return any(
            any(token in key.casefold() for token in ("score", "rating"))
            or _contains_score(child)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(_contains_score(item) for item in value)
    return False


def _contains_p0(value: Any) -> bool:
    if isinstance(value, dict):
        if value.get("severity") == "P0":
            return True
        return any(_contains_p0(child) for child in value.values())
    if isinstance(value, list):
        return any(_contains_p0(item) for item in value)
    return False


def _validate_synthesis(
    synthesis: dict[str, Any], capabilities: dict[str, str]
) -> None:
    if _contains_score(synthesis):
        raise ValueError("aggregate readiness scores are forbidden")
    if synthesis.get("launch_gate") not in LAUNCH_GATES:
        raise ValueError(f"invalid launch gate: {synthesis.get('launch_gate')!r}")
    if synthesis.get("evidence") not in EVIDENCE_STATES:
        raise ValueError(f"invalid evidence state: {synthesis.get('evidence')!r}")
    gates = synthesis.get("gates", [])
    if not isinstance(gates, list):
        raise ValueError("gates must be a list")
    for gate in gates:
        if not isinstance(gate, dict) or gate.get("evidence") not in EVIDENCE_STATES:
            raise ValueError(f"invalid gate evidence: {gate!r}")
        if not isinstance(gate.get("name"), str):
            raise ValueError(f"invalid gate name: {gate!r}")
        if not isinstance(gate.get("proof", []), list):
            raise ValueError(f"invalid gate proof: {gate!r}")
        if not isinstance(gate.get("blocker_ids", []), list):
            raise ValueError(f"invalid gate blockers: {gate!r}")
    if synthesis["launch_gate"] == "READY":
        if synthesis["evidence"] != "VERIFIED":
            raise ValueError("READY requires VERIFIED overall evidence")
        if any(capabilities.get(name) != "available" for name in REQUIRED_CAPABILITIES):
            raise ValueError("READY requires every capability to be available")
        by_name = {gate["name"]: gate for gate in gates}
        if REQUIRED_GATES - by_name.keys():
            raise ValueError("READY requires every hard gate")
        if any(
            by_name[name]["evidence"] != "VERIFIED"
            or not by_name[name].get("proof")
            or by_name[name].get("blocker_ids")
            for name in REQUIRED_GATES
        ):
            raise ValueError("READY requires verified hard gates without blockers")
        if _contains_p0(synthesis):
            raise ValueError("READY cannot contain P0 findings")


def finalize(run: Path, synthesis: dict[str, Any]) -> Path:
    """Seal a vocabulary-valid synthesis after both independent inputs."""
    _, state = _load_state(run)
    _validate_synthesis(synthesis, state["capabilities"])
    return _transition(
        run,
        "awaiting_synthesis",
        "complete",
        "synthesis.json",
        synthesis,
    )


def latest(root: Path) -> Path | None:
    """Return the latest complete snapshot for the same repository target."""
    root = Path(root).resolve()
    target = _context_module().resolve_target(root)
    directory = root / ".oss-ready" / "critique" / _target_key(target["slug"])
    if not directory.is_dir() or directory.is_symlink():
        return None
    for candidate in sorted(directory.iterdir(), reverse=True):
        if not candidate.is_dir() or candidate.is_symlink():
            continue
        try:
            _, state = _load_state(candidate)
        except (OSError, ValueError, KeyError, json.JSONDecodeError):
            continue
        if state.get("state") == "complete":
            return candidate.resolve()
    return None


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _capabilities(values: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"capability must be NAME=STATE: {value}")
        name, state = value.split("=", 1)
        result[name] = state
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    start_parser = subparsers.add_parser("start")
    start_parser.add_argument("root", type=Path)
    start_parser.add_argument("--capability", action="append", default=[])
    for name in ("seal-a", "record-b", "finalize"):
        command = subparsers.add_parser(name)
        command.add_argument("run", type=Path)
        command.add_argument("payload", type=Path)
    latest_parser = subparsers.add_parser("latest")
    latest_parser.add_argument("root", type=Path)
    args = parser.parse_args()

    if args.command == "start":
        print(start(args.root, _capabilities(args.capability)))
    elif args.command == "seal-a":
        print(seal_a(args.run, _read_json(args.payload)))
    elif args.command == "record-b":
        print(record_b(args.run, _read_json(args.payload)))
    elif args.command == "finalize":
        print(finalize(args.run, _read_json(args.payload)))
    elif args.command == "latest":
        result = latest(args.root)
        if result is None:
            return 2
        print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
