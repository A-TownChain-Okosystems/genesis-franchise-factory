# ADR-002: Genesis Engine integration contract and dependency direction

- Status: Proposed
- Date: 2026-12-11
- Scope: `genesis-franchise-factory`
- Related: `docs/ADR-001-CANONICAL-OWNERSHIP.md` and `genesis-engine/docs/architecture/ADR-001-GENESIS-ENGINE-GFF-BOUNDARY.md`

## Context

ADR-001 establishes this repository as the sole source owner for GFF domain logic, specifications, workflow definitions, artifact contracts, lifecycle, DAO reference model, and Game Factory graph. Genesis Engine is a consumer, not their owner.

The Engine currently contains a divergent migration copy under `franchise_factory/gff/` and describes GFF as an integrated subsystem. Its Python workflow executes that local copy. The standalone package distribution is `genesis-franchise-factory` and currently exposes the Python import package `gff`. Integration must prove that import resolution selects the pinned canonical distribution and not the Engine-local migration source.

## Decision

1. GFF remains independently installable, testable, and executable without Genesis Engine.
2. GFF exposes production capabilities through stable, versioned contracts. Engine-specific implementation types must not become part of GFF domain objects.
3. Engine integration is optional and injected through an executor/adapter boundary. GFF core retains a deterministic dry-run/test executor.
4. GFF owns production intent and workflow policy; Engine owns runtime/build execution. GFF may request an Engine operation but cannot reach into Engine internals.
5. GFF owns franchise specification schemas and production artifact/provenance contract semantics. Engine owns internal representations of runtime and build outputs; adapters map them explicitly.
6. Engine depends on an immutable GFF commit or released version. Floating `main`, mutable branch references, and unpinned package ranges are not acceptable integration evidence.
7. The existing `gff` import namespace is not renamed by this ADR. A future package rename requires a separately reviewed compatibility ADR. Until then, Engine must isolate the canonical dependency from its local migration copy and prove the selected module path in CI.
8. GFF does not own Engine lifecycle, ECS, simulation, rendering, physics, networking, platform, editor, or build internals.
9. This ADR does not assert that Engine adapters, provider execution, ATC-VM/Chain integration, or production publishing already exist.

## Contract specification baseline

The proposed v1 contract is documented in [`docs/ENGINE-INTEGRATION-CONTRACT-V1.md`](ENGINE-INTEGRATION-CONTRACT-V1.md), with machine-readable Draft 2020-12 schemas under [`schemas/engine-integration/v1/`](../schemas/engine-integration/v1/). This is a reviewable schema/specification baseline, not an implemented API or runtime adapter. Schema validation fixtures and CI enforcement remain open acceptance work.

The adapter contract must specify:

- **Request identity:** stable request ID, idempotency key, schema version, and correlation ID.
- **Production input:** validated specification reference and immutable content digest.
- **Execution target:** Engine capability and compatibility version, not private module paths.
- **Result:** typed status, output artifact references, content digests, build/runtime compatibility metadata, and evidence references.
- **Failure semantics:** stable error codes, retryability, timeout/cancellation behavior, and partial-result handling.
- **Determinism:** explicit seed/configuration inputs and distinction between deterministic planning and nondeterministic external execution.
- **Security:** least-privilege executor credentials, explicit authorization for side effects, and auditable provenance.
- **Compatibility:** additive evolution rules, supported schema versions, and fail-closed handling of unknown required fields or incompatible Engine capabilities.

Transport may be in-process, CLI, local IPC, or remote API. This ADR does not prematurely select one; the choice must follow deployment, security, and failure-model evidence.

## Dependency and package rules

- Canonical distribution: `genesis-franchise-factory`.
- Current Python import package: `gff`.
- Canonical source: this repository's default branch/release, consumed only through an exact immutable commit or release.
- Engine adapter: owned by `genesis-engine`; it must not vendor or fork GFF domain modules.
- GFF tests remain runnable in isolation without Engine.
- Integration tests run against the exact canonical GFF SHA and exact Engine commit under test.
- CI prints and asserts the imported `gff` module's resolved filesystem location and installed distribution version/commit provenance. Tests importing the embedded Engine copy are not canonical integration evidence.

## Acceptance gates

- **G0 — Inventory:** establish public GFF symbols, Engine consumer call sites, package metadata, and import-path precedence.
- **G1 — Contract:** review/version request, result, error schemas and adapter semantics.
- **G2 — Pin:** choose an immutable GFF commit/release after canonical tests and security/governance checks pass.
- **G3 — Adapter:** implement the Engine-owned adapter without duplicating GFF domain logic.
- **G4 — Verify:** test canonical package import resolution, contract compatibility, idempotency, errors, determinism boundaries, and end-to-end artifact provenance.
- **G5 — Consolidate:** remove or relocate the Engine-local migration copy only after all previous gates pass and rollback evidence is recorded.

## Compatibility and migration

No import rename, source deletion, workflow switch, or production execution-path change is authorized by this ADR alone. The migration must be staged so the canonical package and local migration source cannot both silently satisfy the same `gff` import. If this cannot be demonstrated with the existing package layout, resolve packaging in a separate reviewed change before enabling the dependency.

## Evidence baseline

- GFF `main`: `ecdb3b2bed12eb15773e2101fa5fb019149d7854`
- Engine `main`: `3c2be8c11c00bf5b6a1a4de87760004e9c5d35ef`
- Existing GFF canonical ownership ADR blob: `27eb8a89fedc748b9267343af6d5a271c45ff1f4`
- GFF package metadata: distribution `genesis-franchise-factory`; package discovery `gff*`.

These are inspected baseline identifiers, not evidence that consumer integration is implemented or verified.
