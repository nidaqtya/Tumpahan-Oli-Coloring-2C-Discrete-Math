
import pytest

from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from config.settings import DEFAULT_YAML_SCENARIO


@pytest.fixture(scope="module", autouse=True)
def register_algorithms():
    AlgorithmRegistry.register_coloring_algorithms()


@pytest.mark.parametrize("algorithm", ["greedy", "dsatur"])
def test_dynamic_coloring_validity(algorithm):
    """Memastikan pewarnaan tetap valid setelah penambahan edge konflik."""

    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)
    model = loader.build_graph_model()
    graph = model.nx_graph

    # Pewarnaan awal
    solver = AlgorithmRegistry.create(algorithm, model)
    initial_coloring = solver.run()

    assert graph.number_of_nodes() == 12
    assert graph.number_of_edges() == 15

    # Menambahkan konflik baru antara V7 dan V10
    updated_coloring = solver.handle_dynamic_event({
        "type": "ADD_CONFLICT_EDGE",
        "target_edge": (7, 10),
        "new_weight": 1.0,
        "description": "Penutupan Gang Jaksa"
    })

    # Memastikan struktur graf berubah
    assert graph.number_of_edges() == 16
    assert graph.has_edge(7, 10)

    # Memastikan seluruh simpul sudah diwarnai
    assert set(updated_coloring) == set(graph.nodes)
    assert all(color is not None for color in updated_coloring.values())

    # Memastikan tidak ada konflik warna
    conflicts = [
        (u, v)
        for u, v in graph.edges()
        if updated_coloring[u] == updated_coloring[v]
    ]

    assert conflicts == [], (
        f"{algorithm}: ditemukan konflik warna {conflicts}"
    )

    # Memastikan jumlah warna
    assert len(set(updated_coloring.values())) == 3
