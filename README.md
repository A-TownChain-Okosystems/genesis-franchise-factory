# Genesis Franchise Factory (GFF)

**Repository:** `genesis-franchise-factory`  
**Layer:** L6 — Genesis production platform  
**Status:** EXPERIMENTAL / implementation under controlled verification  
**Ownership:** Canonical production-domain and orchestration source

## Purpose

Genesis Franchise Factory (GFF) is the independent, engine-integrated production system for defining, validating, orchestrating, and tracking franchise production workflows. It is a platform capability, not a game or a title-specific subsystem.

GFF is independent of `genesis-chronicles`. It must remain usable without requiring that flagship title.

## System ownership and dependency boundary

The Genesis platform has two distinct sources of truth:

| System | Owns | Does not own |
|---|---|---|
| `genesis-franchise-factory` | Franchise domain, production workflows, lifecycle policy, production dependency graph, artifact/provenance contracts | Engine runtime, rendering, simulation |
| `genesis-engine` | Runtime, simulation, build/runtime APIs, engine lifecycle | GFF domain policy or production orchestration |
| Engine integration adapter | Translation between validated GFF requests and public Engine APIs | Duplicate GFF business logic |

Dependency direction is explicit and one-way:

```text
genesis-franchise-factory (Production SSOT)
                  |
        versioned public contracts
                  |
          Engine-owned adapter
                  |
                  v
       genesis-engine (Runtime SSOT)
```

The Engine-local `franchise_factory/` directory is a divergent migration copy. It is not a second implementation target and must not receive new GFF domain features. It may be retired only after the agreed migration gates and exact-revision integration evidence are complete.

## Architecture

```text
specs/                 Normative GFF factory specifications
gff/
  core.py              Franchise registry and pipeline orchestration
  dao.py               Franchise DAO domain model
  lifecycle.py         Franchise lifecycle model and transitions
  spec_loader.py       GFF .atc descriptor loading (not an ATCLang compiler)
  workflows.py         Declarative provider-neutral workflows
  artifacts.py         Typed artifact and provenance contracts
  game_factory.py      Production dependency graph and validation
tools/
  validate_specs.py    Specification and governance validation
tests/                 Unit and contract-level regression tests
```

The modules describe the GFF implementation boundary. Their presence does not imply that external providers, publishing, storage, chain execution, ATC-VM integration, or production side effects are operational.

## Specifications and factories

The repository contains the GFF specification set for the AD-20–AD-43 factory domain. Specifications are the normative inputs for implementation and validation. The descriptor loader is not an ATCLang compiler; ATCLang compilation remains owned by the ATCLang project.

Factory and workflow behavior must be validated against the applicable specifications. Do not infer implemented functionality solely from a specification, module name, or README inventory.

## Development

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the repository checks locally:

```bash
python tools/validate_specs.py
ruff check gff tests tools
pytest -q
```

These commands describe the local validation entry points. A successful local run is not, by itself, evidence that the current default branch or a particular pull-request SHA passed CI.

## Verification and release claims

Use exact commit evidence for all verification claims:

- Repository and branch/commit SHA
- Workflow run and job result for that exact SHA
- Relevant test, lint, specification, governance, and security results
- Artifact or report references where generated
- Explicit distinction between implemented, locally tested, CI-verified, integration-verified, and production-verified behavior

Do not describe GFF as production-ready or fully integrated without the corresponding exact-SHA evidence. Open checks, pending security analysis, and unverified integrations must remain visible as blockers.

## Security and side-effect boundaries

- Workflow definitions remain provider-neutral.
- External provider calls and side effects require explicit executor boundaries and authorization.
- Artifact provenance and evidence must remain attributable to their producing workflow and inputs.
- Chain, wallet, and ATC-VM behavior must not be simulated or represented as live integration without verified adapters and tests.
- Fail closed when required specifications, dependencies, permissions, or provenance data are missing.

## Governance

GFF follows the applicable A-TownChain standards and repository governance. Specification changes, public contract changes, and dependency-boundary changes require review and corresponding tests/evidence.

Canonical repository: [A-TownChain-Okosystems/genesis-franchise-factory](https://github.com/A-TownChain-Okosystems/genesis-franchise-factory).

## License

See [LICENSE](LICENSE).
