# OSS-Ready Contract

## Verdict schema

```json
{
  "launch_gate": "READY|BLOCKED",
  "evidence": "VERIFIED|UNVERIFIED|DEGRADED|NOT_APPLICABLE",
  "gates": [
    {
      "name": "public_comprehension",
      "evidence": "VERIFIED|UNVERIFIED|DEGRADED|NOT_APPLICABLE",
      "proof": ["direct observation or artifact"],
      "blocker_ids": ["OSS-001"]
    }
  ]
}
```

No aggregate score. A P0 or non-verified applicable hard gate forces `BLOCKED`.

Hard gates:

1. `confirmed_strategy`: confirmed audience, promise, primary action, and canonical first-value event.
2. `public_comprehension`: anonymous visitor can identify product, intended user, concrete outcome, and next step from public evidence.
3. `clean_install`: canonical install/use path succeeds in a clean supported environment without undocumented intervention.
4. `first_value`: declared first-value event occurs and is observable.
5. `public_surfaces`: primary links, docs, demos, packages, and media resolve anonymously.
6. `trust_posture`: license, maintenance status, support route, and security posture are clear and truthful where applicable.
7. `claim_proof`: public claims and quantitative proof are current and reproducible.
8. `zero_p0`: zero P0 blockers.

`READY` requires all eight named gates with `VERIFIED` evidence, non-empty proof, no blocker IDs,
overall `VERIFIED` evidence, and all required capabilities available. The state helper rejects any
weaker snapshot.

Agent persona walks are `agent-reviewed`. Human task sessions are `human-validated`. Post-launch telemetry is `observed post-launch`. Never relabel one as another.

## Finding schema

```json
{
  "id": "OSS-001",
  "persona": "copy-paste adopter",
  "attempted_task": "reach first useful result",
  "break_point": "exact step or surface",
  "evidence": ["URL, rendered observation, command output, or artifact"],
  "consequence": "visitor impact",
  "severity": "P0|P1|P2|P3",
  "confidence": "high|medium|low",
  "fix": "specific bounded repair",
  "validation": "how the repair will be disproved or verified"
}
```

Severity:

- `P0`: blocks comprehension, safe adoption, first value, legal clarity, or materially contradicts a public promise.
- `P1`: major trust, activation, or sharing failure likely to cause abandonment.
- `P2`: real friction with a workable path.
- `P3`: polish that does not impede the journey.

## Capability and degradation contract

Record `fresh_context`, `browser`, `anonymous_network`, `github_surface`, `package_registry`, and
`clean_room_execution`. The state helper requires all six names. The report opens with provenance.
When a capability is missing:

- say what could not be observed;
- mark affected gates `DEGRADED` or `UNVERIFIED`;
- never infer rendered, anonymous, registry, or execution success from source presence;
- forbid `READY` whenever an applicable hard gate lacks verified evidence.

## Mutation boundary

`critique` is read-only. `polish` may change explicitly requested local repository surfaces. Separate human approval or exact repository authorization is required for commits, pushes, pull requests, public metadata, releases, packages, credentials, announcements, new public claims, and new published captures. Merge and default-branch writes always require explicit authorization.

## Impeccable parity

| Impeccable control | OSS-ready transfer | Deliberate deviation |
|---|---|---|
| `PRODUCT.md` context | private `.oss-ready/BRIEF.md` | kept locally excluded because market intent may be private |
| register selection | repository archetype | OSS surfaces need media/proof by project shape |
| stable UI target | root + `owner/repo` + URL + content revision | dirty-tree hash prevents evidence drift |
| isolated Assessment A | public-only Critique A | anonymous repository visitor, not UI designer |
| detector/browser Assessment B | local facts + rendered GitHub + clean-room run | A is sealed before B starts; strict ordering is stronger than parallel completion |
| degraded provenance banner | same first-line rule | any missing hard-gate evidence blocks readiness |
| heuristic score | binary launch gate + evidence states | launch blockers cannot be averaged away |
| critique snapshot | target-keyed JSON run with verified artifact hashes | stores phase order and capability provenance |
| audit report-only | Critique B report-only | no public `audit` command in v1 |
| polish matching backlog | latest complete same-target snapshot | old revision remains a prior, never present proof |
| use it yourself | clean-room first-value journey | records observable product result and intervention |
| fresh-eyes final pass | fresh Critique A after polish | implementation transcript and prior findings excluded |
| automation is defect evidence | same | clean checks never prove market clarity or value |

## Applicability rule

File, badge, screenshot, demo, graph, roadmap, community, and contributor surfaces are conditional. Judge whether each answers a real visitor question and whether a maintainer owns it. Presence alone is not a pass; absence alone is not a defect.
