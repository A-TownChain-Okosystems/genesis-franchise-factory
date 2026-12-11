# Genesis Engine Integration Contract v1

- Contract version: `1.0.0`
- Status: Proposed; schema baseline only, not a production API
- Owner: `genesis-franchise-factory` (production request/result semantics)
- Consumer: `genesis-engine` (runtime/build execution)
- Schema dialect: JSON Schema Draft 2020-12

## 1. Scope and ownership

This contract defines the boundary between GFF production orchestration and Engine runtime/build execution. It does not prescribe a transport. An in-process adapter, CLI, IPC, or remote transport may carry the same versioned payloads.

GFF owns franchise/workflow intent, specification identity, production graph semantics, and GFF artifact provenance. Engine owns runtime/build execution, Engine-native artifacts, and Engine capability/API compatibility. The Engine adapter maps between the two without copying GFF domain logic.

The contract is additive to the existing GFF types. It does not replace `WorkflowDefinition`, `WorkflowContext`, `ArtifactRef`, or `ArtifactEnvelope`; it defines a stable external boundary so those internal Python types are not leaked as a wire/API contract.

## 2. Schema files

All schemas are stored under `schemas/engine-integration/v1/`:

| Schema | Purpose |
|---|---|
| `production-request.schema.json` | Immutable production intent and execution constraints |
| `production-result.schema.json` | Execution status, output artifacts, and provenance |
| `production-artifact.schema.json` | Content-addressed artifact reference and dependency metadata |
| `production-error.schema.json` | Stable machine-readable failure semantics |

Consumers MUST validate payloads against the matching Draft 2020-12 schema before execution or acceptance. Unknown required semantics and unsupported contract versions MUST fail closed.

## 3. Request semantics

- `requestId` identifies one submitted request; `correlationId` joins logs and evidence across GFF, adapter, and Engine.
- `idempotencyKey` is scoped to the authenticated caller/tenant and operation. The receiver MUST persist the key with a canonical request fingerprint and terminal/in-progress result.
- Repeating the same key with the same fingerprint MUST return the existing request/result and MUST NOT start duplicate work.
- Reusing a key with a different fingerprint MUST fail with `IDEMPOTENCY_CONFLICT`.
- The fingerprint covers contract version, specification digest, workflow ID/version/configuration digest, execution target/API version, seed, input artifact digests, and requested effects. It excludes transport headers and correlation-only metadata.
- Specification and workflow digests use `sha256:<lowercase-hex>`; a reference without a verified matching digest is not executable.
- The seed is explicit and unsigned 64-bit. A deterministic planning request MUST produce a stable plan digest for identical canonical inputs, independent of wall-clock time, process scheduling, map iteration order, or host-specific paths.
- `best-effort` does not claim reproducibility. External network calls, model sampling, clocks, random sources, and remote provider behavior MUST be recorded as nondeterministic inputs/effects where applicable.

## 4. Result and artifact semantics

- A result is correlated to the original request and includes a digest over the canonical result payload, excluding the digest field itself.
- `accepted` and `running` are non-terminal. `succeeded`, `failed`, and `cancelled` are terminal. `partial` is terminal only when the producer explicitly declares which outputs are complete and which are absent; v1 consumers MUST NOT treat partial as success.
- Every artifact MUST have a stable ID, kind, version, producer, media type, and SHA-256 content digest. A URI is a locator, not identity; consumers verify bytes against the digest.
- Artifact dependencies are content-addressed. A changed dependency produces a changed digest and must not silently overwrite an existing immutable artifact identity.
- Provenance binds the GFF version, Engine API version/build, specification digest, workflow digest, seed, plan digest, determinism classification, and evidence references.
- Timestamps are observational metadata and MUST NOT participate in deterministic plan/result digest calculation.

## 5. Authorization and side effects

- An empty `requestedEffects` means no external side effects are requested.
- Any non-empty `requestedEffects` requires an `authorizationRef` issued by a trusted authorization service or authenticated gateway.
- `authorizationRef` is a reference to a server-side decision, not a client assertion of permissions. The receiver MUST resolve and validate it, bind it to caller, request fingerprint, allowed effects, scope, and expiry, and reject mismatches.
- Never trust caller-supplied role names, booleans, or effect grants as authorization.
- The adapter MUST enforce least privilege and deny unlisted effects. Side effects such as filesystem writes, process execution, publishing, chain submission, or payments require separate explicit authorization and audit evidence.
- Retries MUST NOT repeat non-idempotent external effects unless the downstream operation itself supports an idempotency key and the adapter can prove the same operation identity.

## 6. Error and retry semantics

Errors use stable codes from `production-error.schema.json`. `retryable` is an explicit producer decision, not inferred from HTTP status. A retryable error may include `retryAfterSeconds`. Validation, digest, authorization, unsupported-version, and idempotency-conflict errors are non-retryable without changing the request or authorization state.

Cancellation is cooperative. A cancellation acknowledgement does not imply rollback of already committed external side effects; those effects must be reported in evidence and partial-result state.

## 7. Versioning and compatibility

- The contract uses explicit `contractVersion`; v1 is `1.0.0`.
- Patch: schema clarifications that do not alter accepted payloads or semantics.
- Minor: additive optional fields or new enum values only when consumers are designed to reject unknown required behavior safely. Consumers MUST ignore unknown optional metadata but MUST reject unknown execution-critical enum values.
- Major: any breaking field, meaning, digest, authorization, idempotency, or state-machine change.
- Engine API compatibility is declared independently in `requiredEngineApiVersion` and echoed as `engineApiVersion` in results. GFF package version and Engine build version are not substitutes for the contract version.
- Consumers advertise supported contract and Engine API versions before dispatch. No implicit downgrade is allowed.

## 8. Determinism boundary

The current GFF source uses wall-clock time in franchise ID generation and event timestamps. That implementation is not evidence of deterministic production execution. Contract v1 therefore separates:
1. deterministic planning (canonicalized inputs + explicit seed + stable plan digest);
2. deterministic Engine execution (must be separately demonstrated by Engine tests and artifact hashes);
3. nondeterministic external effects (must be declared and evidenced); and
4. unverified behavior (`not-claimed`).

No component may label a run `deterministic-execution` based solely on a deterministic plan.

## 9. Implementation gates

1. Validate all four schemas in CI using the Draft 2020-12 validator declared in the development extra.
2. Maintain positive and negative schema tests, including missing authorization reference for side effects, digest mismatch, and unknown execution capability. Extend fixtures for unsupported contract versions and malformed idempotency keys.
3. Add GFF-side canonicalization/fingerprint/idempotency behavior tests before any adapter implementation.
4. Implement the Engine-owned adapter only after GFF contract review and Engine public capability inventory.
5. Test import isolation separately; this contract does not solve the duplicate `gff` Python namespace.
6. Run exact-SHA GFF and Engine adapter tests. Do not remove the embedded migration source until G0–G5 acceptance evidence is complete.

## 10. Explicit non-claims

This document and its schemas do not implement a transport, queue, adapter, authorization service, persistent idempotency store, deterministic executor, runtime integration, artifact store, or production publishing path. Those remain implementation work and must be evidenced independently.
