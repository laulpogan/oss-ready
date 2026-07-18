# Repository UI Vocabulary

Popular OSS repositories compose a public product surface from identity, action, proof, trust, and community elements. Use this as vocabulary, never a checklist. Reference corpus observed 2026-07-18: [uv](https://github.com/astral-sh/uv), [FastAPI](https://github.com/fastapi/fastapi), [Supabase](https://github.com/supabase/supabase), [Astro](https://github.com/withastro/astro), [PostHog](https://github.com/PostHog/posthog), [shadcn/ui](https://github.com/shadcn-ui/ui), [Home Assistant](https://github.com/home-assistant/core), [Immich](https://github.com/immich-app/immich), and [Bun](https://github.com/oven-sh/bun).

## Surface grammar

- Identity: logo/wordmark, concrete category statement, tagline, repository description, homepage, social preview.
- Discovery: GitHub topics, ecosystem terms, package metadata, organization pinning.
- Action: install command, quickstart, docs, live demo, playground, starter, release/download.
- Product proof: real screenshot, terminal capture, short recording, demo thumbnail, sandbox, before/after, architecture diagram.
- Claim proof: reproducible benchmark graph, compatibility matrix, package version, build/test/security evidence.
- Trust: license, release freshness, changelog, roadmap posture, support, maintenance status, security policy.
- Community: contributors, sponsors, translations, discussions, contribution invitation.
- Momentum: releases, activity/Pulse, dependents, forks/network, traffic, stars—awareness signals only.

## Archetype defaults

### Visual app

Lead with a real current product screenshot or short real workflow recording, then install/demo. Show core workflow and platform support. A mascot or decorative hero may support identity but cannot substitute for the product.

### CLI

Lead with terminal input and meaningful output, fast install, supported shells/platforms, and a short real task. Screenshots are optional; a legible terminal capture or recording can carry proof.

### Library or framework

Lead with the smallest credible code example and its output, package/install command, compatibility, API/docs, and migration or comparison context. Product screenshots rarely help unless there is visible output.

### Platform or service

Lead with system outcome, architecture or workflow, local/self-hosted/cloud boundary, quickstart, and operational trust. Clarify what runs where and what credentials or data leave the machine.

### Template or design system

Lead with rendered examples, live preview/playground, install/copy path, supported stack, component inventory, and customization boundary.

### Infrastructure or headless component

Lead with architecture, integration point, deployment topology, measurable operating behavior, compatibility, and failure/rollback posture. Prefer diagrams and real logs over decorative UI.

## Media rules

- Product media proves or clarifies the primary promise. Use real captures only; never synthesize unshipped UI.
- Verify anonymous access, current UI/version, crop, alt text, light/dark rendering, narrow width, and stable hosting.
- Strip secrets, personal/customer data, local paths, unstable timestamps, and misleading seeded metrics.
- Animated media needs a static fallback, bounded size, readable pacing, and no audio/autoplay dependency.
- Capture from a reproducible state. New public media requires human confirmation.

## Badge rules

Badges earn first-fold space only when they answer a visitor question: release, compatibility, build health, license, distribution, security, or community entry. Link each badge to underlying evidence. Remove broken, stale, redundant, vanity, self-authored claim, and unknown badges. More badges do not mean more trust.

## Graph rules

Star history, contributors, pulls, commits, and traffic show attention or activity, not product quality. Use only when the visitor needs that context and label it honestly. Benchmark graphs require workload, environment, versions, date, method, uncertainty where relevant, and source data. A graph without reproduction context is a claim, not proof.

## Vocabulary test

For each proposed element ask: Which visitor question does this answer? What current evidence backs it? Is it legible and accessible on the rendered public surface? Who maintains it? If any answer is unclear, omit it or report it as unverified.
