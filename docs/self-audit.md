# Self-audit

`oss-ready` audits its own repository with the same context lock, isolated
visitor critique, evidence review, and binary gate it applies elsewhere.

PROVENANCE: isolated Critique A → sealed → isolated Critique B

## Verdict

**`BLOCKED`** at reviewed revision
`6ba2e6e81ed73e869e2ceb6b919038930e6bcaaf`.

The polished feature branch works as a review candidate. The README's canonical
branchless clone still selects placeholder `main`, which contains no `SKILL.md`.
A human must merge the reviewed branch before that public path can pass.

## What changed

The pre-polish snapshot was
`550572aad5918f6632d321c95aa9dac7b9abef17+dirty:3535e91d5445`.
Its public URL returned 404, and the local tree had no README, install path,
license, security route, or contribution guide.

The review branch now provides:

- a positioned README with install, invocation, output shape, scope, and next
  action;
- Apache-2.0 licensing, contribution guidance, and private vulnerability
  reporting;
- accurate repository description, topics, compatibility badges, and social
  preview;
- one semantic workflow visual with useful alt text;
- public continuous integration on Python 3.10 and 3.14.

No star badge appears because the repository has no adoption proof yet. No
quantitative graph appears because no reproducible benchmark exists. No product
screenshot appears because `oss-ready` has no product user interface to prove.

## Blind visitor result

Critique A received only anonymous desktop and mobile captures of the public
feature branch. It correctly identified:

- product: an Agent Skill for open-source adoption and marketing review;
- audience: open-source maintainers using compatible agents;
- differentiator: a revision-bound, isolated, evidence-backed `READY` or
  `BLOCKED` decision;
- next action: clone the skill, then ask an agent to critique a repository;
- expected first value: a read-only report with direct evidence and ordered
  fixes.

Its strongest break point was the visible branch mismatch: the page showed
`agent/standalone-oss-ready`, while the install command did not select that
branch.

## Evidence review

Critique B ran after Critique A was sealed.

| Check | Result |
| --- | --- |
| Anonymous desktop render at 1440 × 1000 | Passed |
| Anonymous narrow render at 390 × 844 | Passed |
| README links, badges, and local assets | Passed |
| Unit suite in exact-commit clean clone | 22 passed |
| Skill Creator validation | Passed with declared `PyYAML==6.0.3` validation dependency |
| GitHub Actions on Python 3.10 and 3.14 | Passed |
| Apache-2.0 detection | Passed |
| Private vulnerability reporting | Enabled |
| Feature-branch clone | Passed at `6ba2e6e` |
| Canonical README clone | Failed adoption gate: cloned `main` with no `SKILL.md` |

The exact canonical journey used a fresh temporary `HOME`:

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/laulpogan/oss-ready.git \
  "$HOME/.agents/skills/oss-ready"
```

The clone exited 0 in one second and resolved to
`d1cf9b8d9802b9d8b96e8c5a2e4e5d9e6333435d` on `main`. Its public files were
only `README.md` and `LICENSE`. GitHub's public contents API returned 404 for
`SKILL.md` on that branch.

The separate feature-branch clone resolved to the reviewed commit, passed all
22 tests, passed Skill Creator validation, and reported no missing local assets
or required repository surfaces.

## Gates

| Gate | Evidence | Blocker |
| --- | --- | --- |
| Confirmed strategy | `VERIFIED` | — |
| Public comprehension | `VERIFIED` | — |
| Clean install | `UNVERIFIED` | OSS-P-001 |
| First value | `UNVERIFIED` | OSS-P-001 |
| Public surfaces | `UNVERIFIED` | OSS-P-001 |
| Trust posture | `UNVERIFIED` | OSS-P-001 |
| Claim proof | `DEGRADED` | OSS-P-004 |
| Zero P0 | `UNVERIFIED` | OSS-P-001 |

## Remaining findings

### OSS-P-001 · P0 · Canonical install has no skill

The documented clone selects `main`, which has no `SKILL.md`. After human review,
merge the candidate to `main`, repeat the unchanged clone in a fresh `HOME`, and
obtain one revision-bound finding from a fresh compatible host.

### OSS-P-002 · P1 · Host compatibility lacks public proof

The README names the Agent Skills protocol but no tested host and version. Name
only a host verified by a clean end-to-end run, then publish one observable
preflight step.

### OSS-P-004 · P2 · Evidence helper omits dirty-content digest

`context.py` binds a review to `HEAD+dirty:<digest>`, but `evidence.py` returned
the same bare HEAD before and after a tracked README change. This is a helper
behavior defect, not repository polish. Fixing it requires a separate product
change and regression tests.

## Resolved findings

- OSS-B-001: public repository now resolves anonymously.
- OSS-B-002: README now covers positioning, install, invocation, expected
  output, limits, and next action.
- OSS-B-003: Apache-2.0 exists and GitHub detects it.
- OSS-B-004: security policy and private reporting route exist.
- OSS-B-005: contribution and test paths exist.
- OSS-P-003: this report now provides the complete public self-case.
- OSS-P-005: contributor instructions now install the declared validation-only
  dependency before running Skill Creator.

## Human validation gaps

No human adopter has completed the install and first-value journey. No host and
version should be presented as verified until that clean run succeeds. This
audit does not merge, release, or promote the branch.
