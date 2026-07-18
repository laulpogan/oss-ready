from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT


def load_script(name: str):
    path = SKILL_ROOT / "scripts" / name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class TestOssReadyLayout(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = {
            "SKILL.md",
            "agents/openai.yaml",
            "references/contract.md",
            "references/personas.md",
            "references/vocabulary.md",
            "scripts/context.py",
            "scripts/evidence.py",
            "scripts/critique_state.py",
            "evals/scenarios.md",
        }
        present = {
            str(path.relative_to(SKILL_ROOT))
            for path in SKILL_ROOT.rglob("*")
            if path.is_file()
            and "__pycache__" not in path.parts
            and ".git" not in path.parts
        }
        self.assertLessEqual(required, present)


class TestContext(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load_script("context.py")

    def test_resolves_github_target_and_writes_private_brief(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "remote",
                    "add",
                    "origin",
                    "git@github.com:Acme/Widget.git",
                ],
                check=True,
            )
            target = self.module.resolve_target(root)
            self.assertEqual(target["slug"], "acme/widget")
            self.module.init_context(root)
            brief = (root / ".oss-ready" / "BRIEF.md").read_text()
            self.assertIn("Canonical first-value event", brief)
            self.assertIn("Confirmation status: UNCONFIRMED", brief)
            self.assertIn(
                ".oss-ready/", (root / ".git" / "info" / "exclude").read_text()
            )

    def test_existing_foreign_brief_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            brief = root / ".oss-ready" / "BRIEF.md"
            brief.parent.mkdir()
            brief.write_text("keep\n")
            with self.assertRaises(FileExistsError):
                self.module.init_context(root)
            self.assertEqual(brief.read_text(), "keep\n")

    def test_revision_changes_with_dirty_content(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            readme = root / "README.md"
            readme.write_text("one\n")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-qm", "initial"], check=True)
            clean = self.module.resolve_target(root)["revision"]
            readme.write_text("two\n")
            dirty = self.module.resolve_target(root)["revision"]
            self.assertNotEqual(clean, dirty)
            self.assertIn("+dirty:", dirty)


class TestEvidence(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load_script("evidence.py")

    def test_collects_surface_vocabulary_without_scoring(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "README.md").write_text(
                "# Widget\n"
                "[![CI](https://img.shields.io/badge/build-passing-green)]"
                "(https://example.test/ci)\n"
                "![Product screenshot](docs/product.png)\n"
                "[Live demo](https://demo.example.test)\n"
                "![Benchmark graph](docs/benchmark.png)\n"
            )
            (root / "LICENSE").write_text("MIT\n")
            result = self.module.collect(root)
            self.assertEqual(result["readme"], "README.md")
            self.assertEqual(result["license_files"], ["LICENSE"])
            self.assertEqual(len(result["badges"]), 1)
            self.assertEqual(len(result["images"]), 3)
            self.assertEqual(len(result["demo_links"]), 1)
            self.assertIn(
                {"label": "CI", "target": "https://example.test/ci"},
                result["links"],
            )
            self.assertNotIn("score", result)

    def test_missing_readme_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            result = self.module.collect(Path(td))
            self.assertIsNone(result["readme"])
            self.assertIn("README", result["missing_surfaces"])

    def test_headings_ignore_fenced_code(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "README.md").write_text(
                "# Widget\n\n```bash\n# shell comment, not a heading\n```\n"
            )
            result = self.module.collect(root)
            self.assertEqual(result["headings"], [{"level": 1, "text": "Widget"}])


class TestCritiqueState(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load_script("critique_state.py")

    def test_enforces_a_before_b_and_persists_complete_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            run = self.module.start(root, self.capabilities())
            with self.assertRaises(self.module.TransitionError):
                self.module.record_b(run, {"findings": []})
            self.module.seal_a(run, {"journey": "blocked at install"})
            self.module.record_b(run, {"findings": [{"severity": "P0"}]})
            self.module.finalize(
                run, {"launch_gate": "BLOCKED", "evidence": "VERIFIED"}
            )
            state = json.loads((run / "state.json").read_text())
            self.assertEqual(state["state"], "complete")
            self.assertEqual(self.module.latest(root), run)

    @staticmethod
    def capabilities(**overrides: str) -> dict[str, str]:
        capabilities = {
            "fresh_context": "available",
            "browser": "available",
            "anonymous_network": "available",
            "github_surface": "available",
            "package_registry": "available",
            "clean_room_execution": "available",
        }
        capabilities.update(overrides)
        return capabilities

    @staticmethod
    def ready_synthesis() -> dict:
        names = (
            "confirmed_strategy",
            "public_comprehension",
            "clean_install",
            "first_value",
            "public_surfaces",
            "trust_posture",
            "claim_proof",
            "zero_p0",
        )
        return {
            "launch_gate": "READY",
            "evidence": "VERIFIED",
            "gates": [
                {"name": name, "evidence": "VERIFIED", "proof": ["observed"], "blocker_ids": []}
                for name in names
            ],
        }

    def test_rejects_invalid_readiness_vocabulary(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            run = self.module.start(root, self.capabilities())
            self.module.seal_a(run, {})
            self.module.record_b(run, {})
            with self.assertRaises(ValueError):
                self.module.finalize(
                    run, {"launch_gate": "7/10", "evidence": "good"}
                )

    def test_requires_complete_capability_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            with self.assertRaises(ValueError):
                self.module.start(root, {"browser": "available"})

    def test_ready_requires_verified_gates_without_blockers(self) -> None:
        synthesis = self.ready_synthesis()
        synthesis["gates"][0]["evidence"] = "UNVERIFIED"
        synthesis["gates"][0]["blocker_ids"] = ["OSS-001"]
        with self.assertRaises(ValueError):
            self.module._validate_synthesis(synthesis, self.capabilities())

    def test_ready_requires_proof_and_zero_p0_findings(self) -> None:
        no_proof = self.ready_synthesis()
        no_proof["gates"][0]["proof"] = []
        with self.assertRaises(ValueError):
            self.module._validate_synthesis(no_proof, self.capabilities())
        with_p0 = self.ready_synthesis()
        with_p0["findings"] = [{"id": "OSS-001", "severity": "P0"}]
        with self.assertRaises(ValueError):
            self.module._validate_synthesis(with_p0, self.capabilities())

    def test_ready_requires_available_capabilities(self) -> None:
        with self.assertRaises(ValueError):
            self.module._validate_synthesis(
                self.ready_synthesis(), self.capabilities(browser="degraded")
            )

    def test_rejects_readiness_score_aliases(self) -> None:
        for key in ("readiness_score", "readiness_rating"):
            synthesis = self.ready_synthesis()
            synthesis[key] = 10
            with self.assertRaises(ValueError):
                self.module._validate_synthesis(synthesis, self.capabilities())

    def test_tampered_snapshot_is_not_latest(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            run = self.module.start(root, self.capabilities())
            self.module.seal_a(run, {"journey": "observed"})
            self.module.record_b(run, {"findings": []})
            self.module.finalize(run, self.ready_synthesis())
            (run / "assessment-a.json").write_text("{}\n")
            self.assertIsNone(self.module.latest(root))

    def test_run_rejects_target_content_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            tracked = root / "README.md"
            tracked.write_text("one\n")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(root), "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-qm", "initial"], check=True)
            run = self.module.start(root, self.capabilities())
            tracked.write_text("two\n")
            with self.assertRaises(ValueError):
                self.module.seal_a(run, {})


class TestSkillInstructions(unittest.TestCase):
    def test_polish_forbids_product_and_authentication_changes(self) -> None:
        text = " ".join((SKILL_ROOT / "SKILL.md").read_text().lower().split())
        for phrase in (
            "application code",
            "runtime behavior",
            "authentication",
            "passkeys",
            "security keys",
            "product promotion gates",
            "report it as a finding",
        ):
            self.assertIn(phrase, text)

    def test_control_plane_and_mutation_contract_are_explicit(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text()
        for phrase in (
            "init",
            "critique",
            "polish",
            "Critique A",
            "Critique B",
            "seal-a",
            "human approval",
            "fresh context",
            "degraded",
        ):
            self.assertIn(phrase, text)
        self.assertNotIn("aggregate score", text.lower())

    def test_behavioral_eval_catalog_covers_anti_checklist_cases(self) -> None:
        text = (SKILL_ROOT / "evals" / "scenarios.md").read_text()
        for marker in (
            "Context starvation",
            "Critique isolation",
            "Clean but unproven",
            "Quickstart trap",
            "Decorative hero",
            "Badge overload",
        ):
            self.assertIn(marker, text)


class TestPublicSurface(unittest.TestCase):
    def test_marketing_and_trust_surfaces_exist(self) -> None:
        for path in (
            "README.md",
            "PRODUCT.md",
            "LICENSE",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "docs/hero.svg",
            "docs/self-audit.md",
        ):
            self.assertTrue((ROOT / path).is_file(), path)

    def test_readme_covers_adoption_journey(self) -> None:
        text = (ROOT / "README.md").read_text()
        for phrase in (
            "Audit the repo visitors see",
            "## Install",
            "## Run it",
            "## What it checks",
            "## How it works",
            "## Self-audit",
            "docs/hero.svg",
            "docs/self-audit.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "LICENSE",
        ):
            self.assertIn(phrase, text)

    def test_readme_avoids_unproven_social_and_benchmark_proof(self) -> None:
        text = (ROOT / "README.md").read_text().lower()
        for forbidden in (
            "shields.io/github/stars",
            "star-history.com",
            "benchmark graph",
            "downloads/month",
        ):
            self.assertNotIn(forbidden, text)
