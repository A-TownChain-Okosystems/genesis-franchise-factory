import pytest

from gff.artifacts import ArtifactKind, ArtifactRef
from gff.game_factory import (
    GAME_FACTORY_GRAPH,
    GameFactoryGraphError,
    dependency_refs,
    topological_order,
    validate_game_factory_graph,
)


def test_game_factory_graph_is_acyclic_and_complete():
    order = topological_order()
    assert len(order) == len(GAME_FACTORY_GRAPH)
    assert order.index("item") < order.index("economy") < order.index("multiplayer")
    assert order.index("build") < order.index("testing") < order.index("liveops")


def test_dependency_resolution_fails_closed():
    node = next(n for n in GAME_FACTORY_GRAPH if n.id == "economy")
    refs = (
        ArtifactRef("game", ArtifactKind.GAME_BIBLE, producer="concept"),
        ArtifactRef("items", ArtifactKind.ITEM, producer="item"),
    )
    assert [ref.kind for ref in dependency_refs(node, refs)] == [ArtifactKind.GAME_BIBLE, ArtifactKind.ITEM]


def test_dependency_resolution_rejects_missing_artifact():
    node = next(n for n in GAME_FACTORY_GRAPH if n.id == "economy")
    with pytest.raises(GameFactoryGraphError, match="Missing dependencies"):
        dependency_refs(node, ())


def test_graph_rejects_cycle():
    from gff.game_factory import GameFactoryNode

    graph = (
        GameFactoryNode("a", ArtifactKind.GAME_BIBLE, (ArtifactKind.WORLD_BIBLE,)),
        GameFactoryNode("b", ArtifactKind.WORLD_BIBLE, (ArtifactKind.GAME_BIBLE,)),
    )
    with pytest.raises(GameFactoryGraphError, match="cycle"):
        topological_order(graph)
