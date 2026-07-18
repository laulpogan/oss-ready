# Standalone oss-ready Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish a tested, self-auditing Agent Skill whose public repository is a professional open-source adoption and marketing surface.

**Architecture:** Keep the Agent Skill at repository root and preserve its three standard-library helpers: immutable context capture, two-pass critique state, and deterministic evidence collection. Build the public README as the product surface, then verify it through isolated human-perspective critique, deterministic checks, rendered inspection, and clean-room installation.

**Tech Stack:** Agent Skills Markdown, Python 3.10+ standard library, `unittest`, GitHub Actions, SVG, GitHub CLI.

## Global Constraints

- Runtime code has no third-party Python dependency and supports Python 3.10 or newer.
- No fake star, download, adoption, benchmark, demo, screenshot, or readiness claim.
- Include badges only after their claim and target resolve.
- Every readiness decision is revision-bound and fails closed on missing critical evidence.
- All authored work stays on `agent/standalone-oss-ready`; create a draft pull request and do not merge.
- Promotion, release, and merge require a human decision.

---

## File map

- `SKILL.md`: routes the audit and enforces context, isolation, and evidence gates.
- `references/contract.md`: defines evidence states and hard readiness rules.
- `references/personas.md`: defines the blind visitor and deterministic auditor.
- `references/vocabulary.md`: defines the OSS marketing-surface checks.
- `scripts/context.py`: captures a stable target manifest and revision.
- `scripts/critique_state.py`: enforces critique ordering, isolation, and provenance.
- `scripts/evidence.py`: inventories public-surface evidence without judging it.
- `tests/test_oss_ready.py`: tests the skill contract and all helpers.
- `README.md`: public positioning, install, demonstration, method, and trust paths.
- `PRODUCT.md`: durable Impeccable context for the README product surface.
- `docs/hero.svg`: explanatory audit-flow visual.
- `docs/self-audit.md`: public, revision-bound self-audit report.
- `.github/workflows/test.yml`: test and Skill Creator validation gate.
- `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`: contributor and trust contract.

### Task 1: Standalone skill contract

**Files:**
- Create: `SKILL.md`
- Create: `agents/openai.yaml`
- Create: `references/contract.md`
- Create: `references/personas.md`
- Create: `references/vocabulary.md`
- Create: `evals/scenarios.md`
- Create: `tests/test_oss_ready.py`

**Interfaces:**
- Consumes: Agent Skills frontmatter and the repository path supplied by the user.
- Produces: a `READY` or `BLOCKED` report with evidence IDs, observation/inference/decision provenance, and ordered fixes.

- [ ] **Step 1: Write standalone contract tests**

Add tests that load the root `SKILL.md` and assert the contract includes context locking, Critique A/B isolation, evidence states `PASS`, `FAIL`, `UNKNOWN`, and `NOT_APPLICABLE`, revision binding, and fail-closed readiness:

```python
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def test_skill_requires_isolated_revision_bound_evidence(self):
        text = (ROOT / "SKILL.md").read_text()
        for phrase in (
            "Critique A",
            "Critique B",
            "stable target",
            "PASS",
            "FAIL",
            "UNKNOWN",
            "NOT_APPLICABLE",
            "BLOCKED",
        ):
            self.assertIn(phrase, text)
```

- [ ] **Step 2: Run the contract test and confirm red**

Run: `python3 -m unittest tests.test_oss_ready.SkillContractTests -v`

Expected: failure because `SKILL.md` does not exist.

- [ ] **Step 3: Copy the proven skill control plane into the standalone root**

Copy `SKILL.md`, `agents/`, `references/`, and `evals/` from the installed `oss-ready` source. Preserve content exactly; change only paths that assumed a parent skill directory.

- [ ] **Step 4: Run the contract test and Skill Creator validator**

Run:

```bash
python3 -m unittest tests.test_oss_ready.SkillContractTests -v
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" .
```

Expected: all contract tests pass and validator prints `Skill is valid!`.

- [ ] **Step 5: Commit the standalone contract**

```bash
git add SKILL.md agents references evals tests/test_oss_ready.py
git commit -m "feat: establish standalone oss-ready contract" -m "Co-Authored-By: Codex <noreply@openai.com>"
```

### Task 2: Evidence and critique helpers

**Files:**
- Create: `scripts/context.py`
- Create: `scripts/critique_state.py`
- Create: `scripts/evidence.py`
- Modify: `tests/test_oss_ready.py`
- Create: `pyproject.toml`
- Create: `.github/workflows/test.yml`

**Interfaces:**
- Produces: `context.py TARGET --output FILE`; `critique_state.py start|record-a|record-b|verify`; `evidence.py TARGET` JSON on standard output.
- Consumes: filesystem paths and JSON state files; uses Python 3.10+ standard library only.

- [ ] **Step 1: Add helper behavior tests**

Cover deterministic manifest hashes, excluded private state, Critique B ordering, Critique A/B artifact hash verification, missing-capability blocking, evidence inventory, and dirty-tree content revisions. Use temporary directories and subprocess calls so tests exercise the public command-line interfaces.

- [ ] **Step 2: Run helper tests and confirm red**

Run: `python3 -m unittest tests.test_oss_ready -v`

Expected: helper tests fail because `scripts/*.py` do not exist.

- [ ] **Step 3: Copy and adapt the proven standard-library helpers**

Copy the three installed `oss-ready` helpers. Keep `.oss-ready`, `.git`, caches, and generated state excluded from target manifests. Preserve non-zero exits for invalid ordering, mismatched hashes, missing capabilities, or failed critical gates.

- [ ] **Step 4: Add repository and continuous-integration configuration**

Set `requires-python = ">=3.10"` in `pyproject.toml`. Configure GitHub Actions to run `python -m unittest discover -s tests -v` and Skill Creator validation on Python 3.10 and 3.14.

- [ ] **Step 5: Run the full helper suite**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/evidence.py . >/tmp/oss-ready-evidence.json
python3 -m json.tool /tmp/oss-ready-evidence.json >/dev/null
```

Expected: all tests pass and evidence output is valid JSON.

- [ ] **Step 6: Commit helpers and automation**

```bash
git add scripts tests pyproject.toml .github/workflows/test.yml
git commit -m "feat: add revision-bound audit helpers" -m "Co-Authored-By: Codex <noreply@openai.com>"
```

### Task 3: Marketing surface and trust files

**Files:**
- Create: `README.md`
- Create: `PRODUCT.md`
- Create: `docs/hero.svg`
- Create: `LICENSE`
- Create: `CONTRIBUTING.md`
- Create: `SECURITY.md`
- Create: `SESSION_LOG_2026_07_18.md`
- Modify: `tests/test_oss_ready.py`

**Interfaces:**
- Consumes: tested install and run commands plus actual repository behavior.
- Produces: a public visitor path from promise to install, proof, method, contribution, security, and license.

- [ ] **Step 1: Add public-surface tests**

Assert that required trust files and the hero exist; README links each one; README contains install, first-run, self-audit, badges, demos/screenshots, community signals, and `READY`/`BLOCKED`; and README contains no star-count badge or unsupported benchmark claim.

- [ ] **Step 2: Run public-surface tests and confirm red**

Run: `python3 -m unittest tests.test_oss_ready.PublicSurfaceTests -v`

Expected: failures identify missing README, visual, and trust files.

- [ ] **Step 3: Write the public README and product context**

Use this content order: one-line promise and verified badges; `docs/hero.svg`; problem statement; install; first run; self-audit; audit vocabulary; Impeccable-derived two-pass method; supported agents; contribution/security/license. State that quantitative graphs and screenshots require real evidence; do not present their absence as a feature.

- [ ] **Step 4: Create the semantic visual and trust files**

Draw four labeled SVG stages—Context Lock, Blind Visitor, Evidence Audit, Human Decision—with high-contrast light/dark colors and real text. Add Apache-2.0 license text, local-test contributor instructions, and GitHub private vulnerability-reporting instructions.

- [ ] **Step 5: Render and inspect the README and SVG**

Render README through GitHub's Markdown API, open the result at desktop and narrow widths, and inspect the SVG at original resolution. Expected: no clipping, illegible text, fake interface chrome, or broken local image.

- [ ] **Step 6: Run tests and commit the marketing surface**

```bash
python3 -m unittest discover -s tests -v
git add README.md PRODUCT.md docs/hero.svg LICENSE CONTRIBUTING.md SECURITY.md SESSION_LOG_2026_07_18.md tests/test_oss_ready.py
git commit -m "docs: build the oss-ready adoption surface" -m "Co-Authored-By: Codex <noreply@openai.com>"
```

### Task 4: Public repository and self-dogfood audit

**Files:**
- Create: `docs/self-audit.md`
- Modify: `README.md`
- Modify: `SESSION_LOG_2026_07_18.md`

**Interfaces:**
- Consumes: one committed revision, two isolated critiques, public GitHub metadata, rendered README, link checks, and clean-room install results.
- Produces: a public evidence report with revision, direct observations, inferences, decisions, failed gates, and ordered fixes.

- [ ] **Step 1: Create the public repository without authored default-branch commits**

Run `gh repo create laulpogan/oss-ready --public --add-readme --license apache-2.0 --description "An Impeccable-style readiness and polish skill for professional open-source repositories."`, add the remote, fetch `main`, and rebase the feature branch root onto `origin/main`.

- [ ] **Step 2: Run isolated Critique A and Critique B**

Give Critique A only the rendered public surface and blind-visitor persona. Give Critique B only the revision plus deterministic verification brief. Save their exact artifacts privately under `.oss-ready/`, record both through `critique_state.py`, and verify hashes and gates.

- [ ] **Step 3: Run Impeccable critique parity**

Capture product context, run isolated visual/director critique and deterministic rendered checks, attempt the HTML/CSS detector against the Markdown target, and record an explicit not-applicable result only if the detector rejects that target type.

- [ ] **Step 4: Write the public self-audit**

Record the audited commit, observed public metadata including actual stars, rendered and link evidence, clean-room result, Critique A and B findings, readiness verdict, and ordered fixes. Mark default-branch installation `BLOCKED` until merge; do not average it away.

- [ ] **Step 5: Link the report and commit**

```bash
git add README.md docs/self-audit.md SESSION_LOG_2026_07_18.md
git commit -m "docs: publish revision-bound self-audit" -m "Co-Authored-By: Codex <noreply@openai.com>"
```

### Task 5: Push, draft pull request, and clean-room verification

**Files:**
- Create: `.github/pull_request_template.md` only if the draft pull request needs repeatable human gates.
- Modify: `docs/self-audit.md` only when final verification changes a recorded fact.

**Interfaces:**
- Consumes: clean worktree, passing tests, public remote, and branch revision.
- Produces: pushed branch, public draft pull request, CI evidence, and verified branch installation.

- [ ] **Step 1: Run final local verification**

Run tests, Skill Creator validation, evidence collection, JSON validation, `git diff --check`, secret-pattern scan, and `git status --short`. Expected: all checks pass and worktree is clean.

- [ ] **Step 2: Push the feature branch and set repository topics**

Push with upstream tracking. Set topics `agent-skills`, `open-source`, `readme`, `repository-audit`, and `developer-marketing` through GitHub CLI.

- [ ] **Step 3: Verify clean-room installation from the feature branch**

Clone `--branch agent/standalone-oss-ready --single-branch` into a new temporary directory, run Skill Creator validation there, run its full tests, and execute `scripts/evidence.py` against itself. Expected: all checks pass without access to the source workspace.

- [ ] **Step 4: Open a draft pull request**

Open a draft pull request to `main` with problem, design, proof, self-audit verdict, and explicit human promotion/merge gate. Do not merge.

- [ ] **Step 5: Monitor continuous integration and reconcile evidence**

Wait for GitHub Actions, inspect failures if any, fix on the feature branch, rerun local checks, and update the self-audit only when facts changed.

- [ ] **Step 6: Report exact handoff state**

Provide repository URL, draft pull request URL, branch, commit, passing checks, current self-audit verdict, blockers, and the single human action required next.
