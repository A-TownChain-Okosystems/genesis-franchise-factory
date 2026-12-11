import pytest

from gff.workflows import (
    DEFAULT_WORKFLOWS,
    FactoryId,
    WorkflowDefinition,
    WorkflowEngine,
    WorkflowError,
    WorkflowRegistry,
    WorkflowStage,
)


def test_workflow_catalog_has_all_factory_ids():
    registry = WorkflowRegistry()
    assert len(registry.all()) == len(FactoryId)
    assert len(DEFAULT_WORKFLOWS) == len(FactoryId)


def test_game_workflow_runs_through_quality_and_records_evidence():
    seen = []

    def executor(stage, context):
        seen.append(stage)
        return context

    result = WorkflowEngine().run(FactoryId.GAME.value, {"name": "Example"}, executor)
    assert seen[0] is WorkflowStage.INPUT
    assert WorkflowStage.QUALITY in seen
    assert result.evidence[-1] == {
        "kind": "workflow.completed",
        "value": FactoryId.GAME.value,
    }


def test_workflow_executor_must_return_context():
    with pytest.raises(WorkflowError, match="invalid context"):
        WorkflowEngine().run(FactoryId.GAME.value, {}, lambda stage, context: {})


def test_workflow_registry_rejects_missing_quality_gate():
    definition = WorkflowDefinition("broken", "Broken", (WorkflowStage.INPUT,), (), ())
    with pytest.raises(WorkflowError, match="QUALITY"):
        WorkflowRegistry((definition,))


def test_workflow_registry_rejects_duplicate_stages():
    definition = WorkflowDefinition(
        "broken",
        "Broken",
        (WorkflowStage.INPUT, WorkflowStage.QUALITY, WorkflowStage.QUALITY),
        (),
        (),
    )
    with pytest.raises(WorkflowError, match="duplicate"):
        WorkflowRegistry((definition,))


def test_empty_workflow_registry_is_rejected():
    with pytest.raises(WorkflowError, match="must not be empty"):
        WorkflowRegistry(())
