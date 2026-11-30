
from pathlib import Path

import pytest

from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader


SCENARIO_PATH = (
    Path(__file__).resolve().parents[1]
    / "cases"
    / "scenarios"
    / "case_oli_sukabumi.yaml"
)


@pytest.fixture(scope="module")
def graph_model():
    loader = ScenarioLoader(SCENARIO_PATH)
    return loader.build_graph_model()


@pytest.fixture(scope="module", autouse=True)
def register_algorithms():
    AlgorithmRegistry.register_coloring_algorithms()


@pytest.mark.parametrize(
    "algorithm_id",
    ["greedy", "dsatur"]
)
def test_coloring_result(algorithm_id, graph_model):
    """Menguji validitas hasil pewarnaan kedua algoritma."""

    solver = AlgorithmRegistry.create(algorithm_id, graph_model)
    result = solver.run()

    graph = graph_model.nx_graph

    # Memastikan seluruh simpul mendapatkan warna.
    assert isinstance(result, dict)
    assert set(result.keys()) == set(graph.nodes)

    # Memeriksa konflik warna pada setiap edge.
    conflicts = [
        (u, v)
        for u, v in graph.edges()
        if result[u] == result[v]
    ]

    assert conflicts == [], (
        f"{algorithm_id} menghasilkan konflik: {conflicts}"
    )

    assert all(color is not None for color in result.values())


def test_dsatur_uses_three_colors(graph_model):
    """Menguji jumlah warna DSATUR pada kasus tumpahan oli."""

    solver = AlgorithmRegistry.create("dsatur", graph_model)
    result = solver.run()

    assert len(set(result.values())) == 3
