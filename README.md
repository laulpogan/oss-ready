<div align="center">

# oss-ready

**Audit the repo visitors see.**

[![Test](https://github.com/laulpogan/oss-ready/actions/workflows/test.yml/badge.svg)](https://github.com/laulpogan/oss-ready/actions/workflows/test.yml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-2b6f77.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-1f4f78.svg)](pyproject.toml)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-b76e28.svg)](https://agentskills.io)

An Agent Skill that reviews an open-source repository as an adoption and
marketing surface—then binds every recommendation to evidence.

</div>

![The oss-ready review moves from context lock through a blind visitor and evidence audit to a human readiness decision](docs/hero.svg)

Code checks tell you whether a repository works. `oss-ready` asks whether a
stranger can understand it, trust it, install it, reach first value, and explain
it to someone else.

It adapts [Impeccable](https://github.com/pbakaus/impeccable)'s context-first,
two-pass critique to open source. The result is not a decorative score. It is a
revision-bound `READY` or `BLOCKED` decision with direct evidence and ordered
fixes.

## Install

Clone the skill into your user-level Agent Skills directory:

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/laulpogan/oss-ready.git \
  "$HOME/.agents/skills/oss-ready"
```

The runtime helpers require Python 3.10 or newer and use only the standard
library.

## Run it

Ask an Agent Skills-compatible agent:

```text
Use oss-ready to critique /path/to/my-repo
```

The agent locks one repository revision, runs a blind visitor critique, verifies
the public and clean-room paths, and returns evidence in this shape:

```text
PROVENANCE: isolated Critique A → sealed → isolated Critique B
BLOCKED

P0 · OSS-002 · Copy-paste adopter stops before first value
Evidence: the documented install command exits 1 in a clean clone
Fix: correct the command and show the expected observable result
Validation: repeat the unchanged README path in a clean environment
```

Other commands:

```text
Use oss-ready to initialize context for /path/to/my-repo
Use oss-ready to polish /path/to/my-repo
```

`critique` is read-only. `polish` changes only approved repository surfaces.

## What it checks

`oss-ready` follows the visitor journey instead of enforcing a universal file
checklist.

| Visitor question | Evidence it inspects |
| --- | --- |
| What is this, and who is it for? | Name, category, promise, audience, differentiation |
| Can I try it? | Prerequisites, install, quickstart, expected output, recovery |
| Does the proof hold? | Real demos, screenshots, examples, benchmarks, claims |
| Can I trust it? | License, releases, compatibility, maintenance, security, support |
| Can I contribute or share it? | Contribution path, stable links, metadata, social preview |

Badges, screenshots, demos, graphs, stars, releases, and community files are
conditional. Each must answer a visitor question and carry current evidence.

## How it works

1. **Lock context.** Confirm audience, promise, primary action, and first-value
   event. Bind the review to one content revision.
2. **Seal the blind read.** Critique A sees only the anonymous public surface.
   It records what a new visitor can perceive without private intent.
3. **Verify the path.** Critique B checks source facts, rendered GitHub,
   anonymous links, claims, and a clean install. It cannot see Critique A.
4. **Decide from gates.** Reconcile both artifacts. Any P0 or unverified hard
   gate forces `BLOCKED`; strong scores elsewhere cannot cancel it.
5. **Polish within scope.** Fix approved README, docs, metadata, and media.
   Missing product capabilities remain findings unless the maintainer separately
   requests product work.
6. **Repeat with fresh eyes.** A new blind critique verifies the result.

The full evidence and mutation rules live in
[the contract](references/contract.md). Evaluation cases live in
[the scenario catalog](evals/scenarios.md).

## Self-audit

`oss-ready` runs on itself. The [self-audit](docs/self-audit.md) records the
pre-polish blockers, exact revision, two isolated critiques, clean-room proof,
public metadata, and final readiness gate.

Current status: **`BLOCKED`.** The review branch passes its deterministic and
rendered checks, but the canonical clone still selects placeholder `main`,
which has no `SKILL.md`. Human merge remains required before the unchanged
install path can pass. The report names every remaining gate and validation.

No star badge appears here because stars are not product proof. No quantitative
graph appears because this project has no reproducible benchmark yet. The
workflow visual explains the method; the self-audit demonstrates the product.

## Scope

`oss-ready` audits and polishes repository presentation. It does not replace
code review, security testing, package validation, or maintainability analysis.
It never adds application code, runtime behavior, authentication, passkeys,
security keys, or product promotion gates as marketing polish.

## Develop

Run the standard-library test suite:

```bash
python3 -m unittest discover -s tests -v
```

Validate the skill with OpenAI's bundled Skill Creator validator when available.
Its YAML parser is a validation-only dependency:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install 'PyYAML==6.0.3'
.venv/bin/python \
  "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution scope and
[SECURITY.md](SECURITY.md) for private vulnerability reporting.

## License

Apache-2.0. See [LICENSE](LICENSE).
