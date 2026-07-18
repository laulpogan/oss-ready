# Standalone oss-ready Design

## Objective

Publish `laulpogan/oss-ready` as a standalone Agent Skill that audits a public
open-source repository as an adoption and marketing surface. The skill must
judge what a first-time visitor can understand, trust, install, and verify—not
repeat general code-quality checks.

## Audience and first-value journey

Primary user: an open-source maintainer preparing a repository for public
adoption. Secondary user: an agent asked to review or polish that repository.

The README must let a new visitor complete this path without prior context:

1. Understand the one-line promise.
2. See the evidence model and audit flow.
3. Install the skill with a verified command.
4. Run it against a repository.
5. Inspect a real self-audit and understand `READY` versus `BLOCKED`.

## Product contract

`oss-ready` applies Impeccable's critique model to repositories:

- lock product context before judgment;
- separate a blind-visitor critique from deterministic verification;
- require observation, inference, and decision provenance;
- bind evidence to one revision;
- block readiness when critical public-path evidence is absent;
- produce a ranked, concrete fix list instead of a decorative score.

Its scope is deliberately narrow: public repository presentation, adoption,
trust, and marketing readiness. It does not replace code review, security
testing, package validation, or maintainability analysis.

## Repository layout

The public repository will use the Agent Skills root layout:

```text
README.md                         marketing and adoption surface
PRODUCT.md                        persistent Impeccable product context
SKILL.md                          skill control plane
agents/openai.yaml                Codex discovery metadata
references/contract.md            gates and evidence contract
references/personas.md            blind-visitor review personas
references/vocabulary.md          OSS surface vocabulary
scripts/context.py                immutable target snapshot
scripts/critique_state.py         two-pass state and provenance validator
scripts/evidence.py               deterministic repository evidence collector
evals/scenarios.md                evaluation scenarios
tests/test_oss_ready.py           contract and helper tests
pyproject.toml                    Python and test configuration
LICENSE                           Apache-2.0 license
CONTRIBUTING.md                   contributor path
SECURITY.md                       private vulnerability reporting path
.github/workflows/test.yml        reproducible continuous-integration gate
docs/hero.svg                     semantic workflow visual
docs/self-audit.md                revision-bound self-dogfood report
docs/superpowers/specs/           approved design record
docs/superpowers/plans/           implementation plan
SESSION_LOG_2026_07_18.md         work and decision record
```

The runtime skill has no third-party Python dependency and supports Python
3.10 or newer.

## README information architecture

The README acts as a compact product page, in this order:

1. Name, one-sentence promise, and only verified badges.
2. Branded workflow visual showing context lock, blind visitor, evidence
   audit, and `READY`/`BLOCKED` decision.
3. Why it exists and the gap it fills.
4. Verified install and first-run commands.
5. A real self-audit result linked to its evidence report.
6. What the skill checks, expressed in familiar OSS vocabulary: positioning,
   badges, install path, examples, demos, screenshots, API proof, trust files,
   community signals, release proof, and contribution path.
7. How the two-pass Impeccable-derived review works.
8. Supported agents, contribution, security, and license links.

Copy stays direct, technical, and evidence-led. No inflated claims, generic
AI language, fake testimonials, or unsupported adoption numbers.

## Badge, star, graph, demo, and screenshot policy

- Include continuous-integration, Apache-2.0, and Agent Skills badges only
  when their targets resolve and their claims are true.
- Do not add a star-count or download badge at launch. GitHub already exposes
  the real count, and zero is not useful proof. The self-audit records the
  observed star count without decorating it.
- Do not add a quantitative graph until a committed, repeatable benchmark
  produces the numbers shown.
- Include one semantic workflow visual because it explains the audit model.
- Include a real self-audit artifact as the product demonstration.
- Do not fabricate a terminal capture or product screenshot. Add screenshots
  only when they show a real user interface or real execution that prose and
  the evidence report cannot explain as clearly.

## Self-audit and Impeccable parity

The repository must use `oss-ready` on its own public surface. The audit uses
one stable revision and two isolated reviews:

- Critique A receives only the public surface and acts as a first-time visitor.
- Critique B verifies files, links, claims, install steps, rendered output,
  public metadata, and clean-room execution without seeing Critique A.

The combined report must distinguish direct observations from inferences and
decisions. Missing critical evidence yields `BLOCKED`; no average score can
cancel a failed gate.

Impeccable review applies the same context-first, dual-critique, anti-pattern,
and polish gates to the README as a marketing surface. HTML/CSS-specific
detectors may be marked not applicable only after a real attempted run records
the mismatch.

## Distribution and public release

Create public GitHub repository `laulpogan/oss-ready`. GitHub creates the
default branch; all authored work lands on `agent/standalone-oss-ready` and is
submitted through a draft pull request. Do not merge without explicit user
approval.

Set a concise repository description and relevant topics. Verify installation
from the public feature branch in a clean temporary home before claiming the
repository is ready. A default-branch install remains a documented blocker
until the pull request merges.

## Verification and success criteria

The deliverable is successful when:

- all contract and helper tests pass on Python 3.10+;
- Skill Creator validation passes at repository root;
- the evidence collector runs against the repository;
- the README renders without broken local assets or links;
- the SVG remains legible in light and dark contexts;
- public repository metadata and branch protection assumptions are checked;
- clean-room installation from the pushed branch succeeds;
- two isolated Impeccable critiques and two isolated `oss-ready` critiques
  produce evidence-bound findings;
- the self-audit truthfully reports `READY` or `BLOCKED` for the audited
  revision; and
- a public draft pull request exposes every change for human review.

## Non-goals

- No package registry publication.
- No hosted documentation site.
- No GitHub star acquisition or synthetic social proof.
- No benchmark chart without a reproducible benchmark.
- No merge, release, or promotion without a human decision.
