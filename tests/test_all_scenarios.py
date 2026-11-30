from pathlib import Path
import pytest

from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from config.settings import CASES_DIR, SCENARIO_FILE_PATTERNS


def _discover_scenario_files():
    files = []

    for pattern in SCENARIO_FILE_PATTERNS:
        files.extend(CASES_DIR.glob(pattern))

    return sorted(set(files))


SCENARIO_FILES = _discover_scenario_files()


@pytest.fixture(scope="module", autouse=True)
def register_algorithms():
    AlgorithmRegistry.register_coloring_algorithms()


@pytest.mark.parametrize("yaml_path", SCENARIO_FILES, ids=lambda p: p.stem)
def test_scenario_pipeline_contract(yaml_path: Path):
    """Menguji kontrak pipeline Graph Coloring."""

    loader = ScenarioLoader(yaml_path)

    metadata = loader.get_metadata()
    assert metadata.get("case_id")
    assert metadata.get("title")

    for algorithm in ["greedy", "dsatur"]:
        model = loader.build_graph_model()
        graph = model.nx_graph

        assert graph.number_of_nodes() > 0
        assert graph.number_of_edges() > 0

        solver = AlgorithmRegistry.create(algorithm, model)
        coloring = solver.run()

        assert isinstance(coloring, dict)
        assert set(coloring) == set(graph.nodes)
        assert all(color is not None for color in coloring.values())

        conflicts = [
            (u, v)
            for u, v in graph.edges()
            if coloring[u] == coloring[v]
        ]

        assert conflicts == [], (
            f"{yaml_path.name} ({algorithm}): "
            f"konflik warna ditemukan: {conflicts}"
        )