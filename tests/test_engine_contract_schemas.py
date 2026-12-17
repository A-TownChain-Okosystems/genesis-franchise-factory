import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas" / "engine-integration" / "v1"


@pytest.fixture(scope="module")
def contract_schemas():
    schemas = {
        path.name: json.loads(path.read_text(encoding="utf-8"))
        for path in SCHEMA_DIR.glob("*.schema.json")
    }
    registry = Registry()
    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)
        registry = registry.with_resource(
            schema["$id"],
            Resource.from_contents(schema),
        )
    return schemas, registry


def validator(name, contract_schemas):
    schemas, registry = contract_schemas
    return Draft202012Validator(
        schemas[name],
        registry=registry,
        format_checker=FormatChecker(),
    )


def valid_request():
    return {
        "contractVersion": "1.0.0",
        "requestId": "123e4567-e89b-12d3-a456-426614174000",
        "idempotencyKey": "tenantA.operation.00000001",
        "correlationId": "123e4567-e89b-12d3-a456-426614174001",
        "specification": {
            "specId": "game.factory",
            "specVersion": "1.0.0",
            "contentDigest": "sha256:" + "a" * 64,
        },
        "workflow": {
            "workflowId": "game",
            "workflowVersion": "1",
            "configurationDigest": "sha256:" + "b" * 64,
        },
        "execution": {
            "targetCapability": "genesis.runtime.execute",
            "requiredEngineApiVersion": "1.0.0",
            "seed": 42,
            "planningMode": "deterministic",
        },
        "requestedEffects": [],
    }


def test_all_contract_schemas_are_valid_draft_2020_12(contract_schemas):
    schemas, _ = contract_schemas
    assert set(schemas) == {
        "production-artifact.schema.json",
        "production-error.schema.json",
        "production-request.schema.json",
        "production-result.schema.json",
    }


def test_request_without_side_effects_needs_no_authorization_ref(contract_schemas):
    request = valid_request()
    validator("production-request.schema.json", contract_schemas).validate(request)


def test_request_with_side_effect_requires_authorization_ref(contract_schemas):
    request = valid_request()
    request["requestedEffects"] = ["filesystem.write"]
    request_validator = validator("production-request.schema.json", contract_schemas)

    with pytest.raises(ValidationError):
        request_validator.validate(request)

    request["authorizationRef"] = "authz://decision/123"
    request_validator.validate(request)


def test_seed_enforces_unsigned_64_bit_boundary(contract_schemas):
    request = valid_request()
    request["execution"]["seed"] = 18446744073709551615
    request_validator = validator("production-request.schema.json", contract_schemas)
    request_validator.validate(request)

    request["execution"]["seed"] = 18446744073709551616
    with pytest.raises(ValidationError):
        request_validator.validate(request)


def test_request_rejects_malformed_idempotency_key(contract_schemas):
    request = valid_request()
    request["idempotencyKey"] = "short"
    with pytest.raises(ValidationError):
        validator("production-request.schema.json", contract_schemas).validate(request)


def test_request_rejects_unsupported_contract_version(contract_schemas):
    request = valid_request()
    request["contractVersion"] = "2.0.0"
    with pytest.raises(ValidationError):
        validator("production-request.schema.json", contract_schemas).validate(request)


def test_request_rejects_unknown_engine_capability(contract_schemas):
    request = valid_request()
    request["execution"]["targetCapability"] = "genesis.internal.private_api"
    with pytest.raises(ValidationError):
        validator("production-request.schema.json", contract_schemas).validate(request)


def test_artifact_requires_sha256_content_digest(contract_schemas):
    artifact = {
        "id": "artifact-1",
        "kind": "game-bible",
        "version": "1.0.0",
        "producer": "gff",
        "contentDigest": "sha256:not-a-digest",
        "mediaType": "application/json",
    }
    with pytest.raises(ValidationError):
        validator("production-artifact.schema.json", contract_schemas).validate(artifact)


def test_result_resolves_artifact_and_error_schemas(contract_schemas):
    result = {
        "contractVersion": "1.0.0",
        "requestId": "123e4567-e89b-12d3-a456-426614174000",
        "correlationId": "123e4567-e89b-12d3-a456-426614174001",
        "status": "failed",
        "resultDigest": "sha256:" + "c" * 64,
        "artifacts": [
            {
                "id": "artifact-1",
                "kind": "game-bible",
                "version": "1.0.0",
                "producer": "gff",
                "contentDigest": "sha256:" + "e" * 64,
                "mediaType": "application/json",
            }
        ],
        "provenance": {
            "gffVersion": "0.1.0",
            "engineApiVersion": "1.0.0",
            "specificationDigest": "sha256:" + "a" * 64,
            "workflowDigest": "sha256:" + "b" * 64,
            "seed": 42,
            "planDigest": "sha256:" + "d" * 64,
            "determinism": "not-claimed",
        },
        "error": {
            "code": "ENGINE_FAILURE",
            "message": "Engine execution failed",
            "retryable": False,
            "stage": "execute",
        },
    }
    result_validator = validator("production-result.schema.json", contract_schemas)
    result_validator.validate(result)

    result["status"] = "partial"
    with pytest.raises(ValidationError):
        result_validator.validate(result)

    result["partial"] = {
        "completedArtifactIds": ["artifact-1"],
        "missingOutputs": ["runtime-package"],
    }
    result_validator.validate(result)
