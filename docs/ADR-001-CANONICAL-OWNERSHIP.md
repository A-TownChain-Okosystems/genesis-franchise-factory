# ADR-001: Canonical ownership and Genesis Engine integration

- Status: Accepted for implementation sequencing
- Date: 2026-12-11
- Decision owners: A-TownChain repository governance

## Context

The repository registry assigns the `genesis_content_factory` capability to `genesis-franchise-factory`. A second, independently evolving implementation exists under `genesis-engine/franchise_factory/gff` (and the corresponding subtree in `a-townchain/ai/genesis-engine/franchise_factory/gff`). The copies have diverged in `core.py`, `dao.py`, `lifecycle.py`, and `spec_loader.py`; the engine copy also contains the workflow catalog, artifact contracts, and Game Factory dependency graph.

## Decision

1. `genesis-franchise-factory` is the sole source owner for GFF domain logic, specifications, workflow definitions, artifact contracts, lifecycle, DAO reference model, and Game Factory graph.
2. Genesis Engine owns generic runtime, simulation, asset, build, and editor capabilities. It may provide adapters/executors to GFF through stable interfaces; it must not maintain a second GFF domain implementation.
3. GFF must not import Genesis Chronicles. Engine integration remains optional and injected; GFF core remains runnable without an Engine installation.
4. The engine-local copy is a migration source only until canonical package coverage and consumer integration are verified. It is not a second authority.
5. No source deletion or runtime switch is permitted until the canonical package contains the required feature/test coverage, the consumer dependency is pinned to an exact released commit, and integration CI passes.

## Migration gates

- G1: Canonical GFF includes all required feature modules and regression tests.
- G2: Canonical GFF test, spec, Ruff, governance, and security workflows pass on the proposed commit.
- G3: Genesis Engine consumes the pinned canonical package through an adapter boundary; no local GFF implementation remains active.
- G4: Monorepo subtree and ecosystem evidence are synchronized to exact source SHAs.
- G5: Exact-SHA integration tests pass; only then may the migration source be removed.

## Current limitations

This ADR does not claim that Engine adapters, ATC-VM/Chain binding, GCL integration, provider execution, or on-chain DAO contracts are implemented. The DAO remains a Python reference model. The current GFF package remains experimental until the gates above are met.
