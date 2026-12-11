import pytest

from gff.artifacts import (
    ArtifactContractError,
    ArtifactEnvelope,
    ArtifactKind,
    ArtifactRef,
    validate_artifact,
)


def test_artifact_contract_accepts_valid_envelope():
    artifact = ArtifactEnvelope(
        ref=ArtifactRef("game-1", ArtifactKind.GAME_BIBLE, producer="concept"),
    )
    validate_artifact(artifact)


def test_artifact_contract_rejects_missing_producer():
    artifact = ArtifactEnvelope(ref=ArtifactRef("game-1", ArtifactKind.GAME_BIBLE))
    with pytest.raises(ArtifactContractError, match="producer"):
        validate_artifact(artifact)


def test_artifact_evidence_is_recorded():
    artifact = ArtifactEnvelope(
        ref=ArtifactRef("game-1", ArtifactKind.GAME_BIBLE, producer="concept")
    )
    artifact.add_evidence("schema.valid", True)
    assert artifact.evidence == [{"kind": "schema.valid", "value": True}]
