import pytest

from gff.artifacts import (
    ArtifactContractError,
    ArtifactEnvelope,
    ArtifactKind,
    ArtifactRef,
    validate_artifact,
)
from gff.game_factory import (
    GAME_FACTORY_GRAPH,
    GameFactoryGraphError,
    GameFactoryNode,
    dependency_refs,
    topological_order,
    validate_game_factory_graph,
)
from gff.workflows import (
    DEFAULT_WORKFLOWS,
    GAME_SUBSYSTEMS,
    FactoryId,
    WorkflowContext,
    WorkflowEngine,
    WorkflowError,
    WorkflowRegistry,
    WorkflowStage,
)


def test_workflow_catalog_is_complete_and_quality_gated():
    registry = WorkflowRegistry()
    assert len(registry.all()) == 17
    assert len({workflow.id for workflow in DEFAULT_WORKFLOWS}) == 17
    assert registry.get(FactoryId.GAME.value).stages[0] is WorkflowStage.INPUT
    assert WorkflowStage.QUALITY in registry.get(FactoryId.GAME.value).stages
    assert "world" in GAME_SUBSYSTEMS


def test_workflow_execution_records_completion_evidence():
    seen = []

    def executor(stage, context):
        seen.append(stage)
        return context

    result = WorkflowEngine().run(
        FactoryId.GAME.value, {"name": "Example"}, executor
    )
    assert seen[0] is WorkflowStage.INPUT
    assert WorkflowStage.QUALITY in seen
    assert result.evidence[-1] == {
        "kind": "workflow.completed",
        "value": FactoryId.GAME.value,
    }


def test_workflow_unknown_id_fails_closed():
    with pytest.raises(WorkflowError, match="Unknown workflow"):
        WorkflowEngine().run("unknown", {}, lambda stage, context: context)


def test_workflow_rejects_missing_quality_gate():
    from gff.workflows import WorkflowDefinition

    definition = WorkflowDefinition(
        "invalid",
        "Invalid",
        (WorkflowStage.INPUT, WorkflowStage.PRODUCE),
        (),
        (),
    )
    with pytest.raises(WorkflowError, match="QUALITY"):
        WorkflowRegistry((definition,))


def test_workflow_rejects_duplicate_ids():
    from gff.workflows import WorkflowDefinition

    definition = WorkflowDefinition(
        "same",
        "Duplicate",
        (WorkflowStage.INPUT, WorkflowStage.QUALITY),
        (),
        (),
    )
    with pytest.raises(WorkflowError, match="ids must be unique"):
        WorkflowRegistry((definition, definition))


def test_workflow_rejects_invalid_executor_result():
    with pytest.raises(WorkflowError, match="invalid context"):
        WorkflowEngine().run(
            FactoryId.GAME.value, {}, lambda stage, context: None
        )


def test_artifact_contract_accepts_valid_provenance():
    artifact = ArtifactEnvelope(
        ArtifactRef("game-build", ArtifactKind.BUILD, producer="build"),
        payload={"target": "desktop"},
    )
    validate_artifact(artifact)
    artifact.add_evidence("build.sha256", "abc123")
    assert artifact.evidence == [{"kind": "build.sha256", "value": "abc123"}]


@pytest.mark.parametrize(
    ("reference", "message"),
    [
        (ArtifactRef("", ArtifactKind.BUILD, producer="build"), "artifact.id"),
        (ArtifactRef("build", ArtifactKind.BUILD, version="", producer="build"), "version"),
        (ArtifactRef("build", ArtifactKind.BUILD, producer=""), "producer"),
    ],
)
def test_artifact_contract_rejects_incomplete_provenance(reference, message):
    with pytest.raises(ArtifactContractError, match=message):
        validate_artifact(ArtifactEnvelope(reference))


def test_artifact_contract_rejects_dependency_without_id():
    artifact = ArtifactEnvelope(
        ArtifactRef("build", ArtifactKind.BUILD, producer="build"),
        dependencies=(ArtifactRef("", ArtifactKind.ITEM, producer="item"),),
    )
    with pytest.raises(ArtifactContractError, match="dependency id"):
        validate_artifact(artifact)


def test_game_factory_graph_is_complete_and_acyclic():
    order = topological_order()
    assert len(order) == len(GAME_FACTORY_GRAPH)
    assert (
        order.index("item")
        < order.index("economy")
        < order.index("multiplayer")
        < order.index("build")
        < order.index("testing")
        < order.index("liveops")
    )


def test_game_factory_graph_rejects_missing_producer():
    graph = (
        GameFactoryNode("build", ArtifactKind.BUILD, (ArtifactKind.GAME_BIBLE,)),
    )
    with pytest.raises(GameFactoryGraphError, match="no producer"):
        validate_game_factory_graph(graph)


def test_game_factory_graph_rejects_cycles():
    graph = (
        GameFactoryNode("a", ArtifactKind.GAME_BIBLE, (ArtifactKind.WORLD_BIBLE,)),
        GameFactoryNode("b", ArtifactKind.WORLD_BIBLE, (ArtifactKind.GAME_BIBLE,)),
    )
    with pytest.raises(GameFactoryGraphError, match="cycle"):
        topological_order(graph)


def test_game_factory_dependency_resolution_is_ordered():
    node = next(node for node in GAME_FACTORY_GRAPH if node.id == "economy")
    game = ArtifactRef("game", ArtifactKind.GAME_BIBLE, producer="concept")
    item = ArtifactRef("items", ArtifactKind.ITEM, producer="item")
    assert dependency_refs(node, (game, item)) == (game, item)


def test_game_factory_dependency_resolution_fails_closed():
    node = next(node for node in GAME_FACTORY_GRAPH if node.id == "economy")
    with pytest.raises(GameFactoryGraphError, match="Missing dependencies"):
        dependency_refs(node, ())
