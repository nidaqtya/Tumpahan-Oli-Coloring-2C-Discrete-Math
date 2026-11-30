from pathlib import Path
import pytest
from cases.scenario_loader import ScenarioLoader
from config.settings import DEFAULT_YAML_SCENARIO
from core.graph_model import SpatialGraphModel


def test_scenario_loader_file_not_found():
    """Memastikan loader melempar FileNotFoundError jika path YAML tidak valid."""
    with pytest.raises(FileNotFoundError):
        ScenarioLoader("invalid/path/non_existent.yaml")


def test_scenario_loader_structure():
    """Memastikan loader membaca metadata, topologi, dan execution_plan dengan benar."""
    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)

    metadata = loader.get_metadata()
    assert "case_id" in metadata
    assert "title" in metadata

    plan = loader.get_execution_plan()
    assert "start_node" in plan
    assert "goal_node" in plan
    assert "events" in plan
    assert isinstance(plan["events"], list)


def test_build_graph_model_integrity():
    """Memastikan YAML berhasil dikonversi menjadi SpatialGraphModel."""

    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)
    model = loader.build_graph_model()

    assert isinstance(model, SpatialGraphModel)

    G = model.nx_graph

    # Memastikan graf memiliki node dan edge
    assert G.number_of_nodes() > 0
    assert G.number_of_edges() > 0

    # Memastikan setiap node memiliki label dan posisi
    for node in G.nodes:
        assert "label" in G.nodes[node]
        assert "pos" in G.nodes[node]

    # Memastikan setiap edge memiliki bobot
    for u, v, data in G.edges(data=True):
        assert "weight" in data