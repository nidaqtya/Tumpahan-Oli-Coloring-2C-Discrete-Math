import argparse
import sys
import time
import textwrap
from pathlib import Path
from typing import List, Optional

from algorithms.registry import AlgorithmRegistry, resolve_algorithm_key
from cases.scenario_loader import ScenarioLoader
from config.settings import DEFAULT_ALGORITHM
from core.simulation_runner import SimulationResult, SimulationRunner
from scripts.cli_utils import collect_scenario_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scripts.run_benchmark",
        description="Benchmark runtime & step count untuk satu, beberapa, atau seluruh skenario.",
    )
    parser.add_argument(
        "scenarios",
        nargs="*",
        help="Path file YAML dan/atau folder skenario. Kosongkan untuk memakai default/batch.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Benchmark seluruh skenario di folder cases/scenarios.",
    )
    parser.add_argument(
        "-a",
        "--algorithm",
        default=None,
        help="Registry key/alias algoritma (mis. pathfinding, spanning_tree).",
    )
    return parser


def run_single(
    yaml_path: Path, algorithm_override: Optional[str] = None
):
    loader = ScenarioLoader(yaml_path)
    metadata = loader.get_metadata()
    plan = loader.get_execution_plan()
    graph_model = loader.build_graph_model()

    algorithm_key = resolve_algorithm_key(
        algorithm_override, plan, metadata, DEFAULT_ALGORITHM
    )
    solver = AlgorithmRegistry.create(algorithm_key, graph_model)

    result = SimulationRunner(solver=solver, plan=plan, metadata=metadata).execute()
    return algorithm_key, solver, result


def compare_algorithms(yaml_path):
    import time

    from cases.scenario_loader import ScenarioLoader

    results = {}

    for algorithm in ["greedy", "dsatur"]:
        loader = ScenarioLoader(yaml_path)
        graph_model = loader.build_graph_model()
        graph = graph_model.nx_graph

        solver = AlgorithmRegistry.create(algorithm, graph_model)

        start_time = time.perf_counter()
        coloring = solver.run()
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        conflicts = [
            (u, v)
            for u, v in graph.edges()
            if coloring[u] == coloring[v]
        ]

        results[algorithm] = {
            "coloring": coloring,
            "colors": len(set(coloring.values())),
            "conflicts": conflicts,
            "valid": len(conflicts) == 0,
            "elapsed_ms": elapsed_ms,
        }

    color_names = {
        0: "Merah",
        1: "Biru",
        2: "Kuning",
        3: "Hijau",
    }

    def get_color_groups(coloring):
        groups = {}

        for node, color in coloring.items():
            groups.setdefault(color, []).append(node)

        return groups

    greedy = results["greedy"]
    dsatur = results["dsatur"]

    greedy_groups = get_color_groups(greedy["coloring"])
    dsatur_groups = get_color_groups(dsatur["coloring"])

    print("\n" + "=" * 66)
    print("                   PERBANDINGAN GREEDY VS DSATUR")
    print("=" * 66)

    print(f"{'ASPEK':<25}{'GREEDY':<24}{'DSATUR':<24}")
    print("-" * 66)

    print(f"{'Jumlah simpul':<25}{12:<24}{12:<24}")
    print(f"{'Jumlah sisi konflik':<25}{15:<24}{15:<24}")
    print(f"{'Jumlah warna':<25}{greedy['colors']:<24}{dsatur['colors']:<24}")
    print(f"{'Konflik warna':<25}{str(greedy['conflicts']):<24}{str(dsatur['conflicts']):<24}")
    print(f"{'Validitas':<25}{str(greedy['valid']):<24}{str(dsatur['valid']):<24}")
    print(
        f"{'Waktu (ms)':<25}"
        f"{greedy['elapsed_ms']:<24.4f}"
        f"{dsatur['elapsed_ms']:<24.4f}"
    )

    print("\n" + "-" * 66)
    print("                     PEMBAGIAN WARNA")
    print("-" * 66)

    print(f"{'WARNA':<12}{'GREEDY':<32}{'DSATUR':<28}")
    print("-" * 66)

    for color in range(max(
        max(greedy_groups.keys(), default=-1),
        max(dsatur_groups.keys(), default=-1)
    ) + 1):

        name = color_names.get(color, f"Warna {color}")

        greedy_nodes = str([
            f"V{node}" for node in greedy_groups.get(color, [])
        ])

        dsatur_nodes = str([
            f"V{node}" for node in dsatur_groups.get(color, [])
        ])

        greedy_lines = textwrap.wrap(
            greedy_nodes,
            width=29,
            subsequent_indent=" " * 3
        )

        dsatur_lines = textwrap.wrap(
            dsatur_nodes,
            width=25,
            subsequent_indent=" " * 3
        )

        max_lines = max(len(greedy_lines), len(dsatur_lines))

        for i in range(max_lines):
            label = name if i == 0 else ""
            left = greedy_lines[i] if i < len(greedy_lines) else ""
            right = dsatur_lines[i] if i < len(dsatur_lines) else ""

            print(f"{label:<12}{left:<32}{right:<28}")

    print("-" * 66 + "\n")
    print("KESIMPULAN")

    if greedy["valid"] and dsatur["valid"]:
        if greedy["colors"] == dsatur["colors"]:
            print("Kedua algoritma menghasilkan jumlah warna yang sama dan valid.")
        else:
            print("Kedua algoritma valid, tetapi jumlah warna yang dihasilkan berbeda.")
    else:
        print("Terdapat algoritma yang menghasilkan pewarnaan tidak valid.")

    print("=" * 66)

    return results

def main(argv: Optional[List[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    scenario_paths = collect_scenario_paths(args.scenarios, include_all=args.all)

    rows = []
    for yaml_path in scenario_paths:
        algorithm_key, solver, result = run_single(
            yaml_path, algorithm_override=args.algorithm
        )
        rows.append(
            {
                "case": result.metadata.get("case_id", yaml_path.stem),
                "algorithm": result.algorithm_name,
                "steps": solver.step_count,
                "initial_ms": result.initial_elapsed_ms,
                "reroute_ms": sum(r.elapsed_ms for r in result.reroutes),
            }
        )

    print("\n------------------------- BENCHMARK RESULTS -------------------------")
    print(f" {'Case':<30} {'Algorithm':<18} {'Steps':>6} {'Init (ms)':>12} {'Reroute (ms)':>14}")
    print(" " + "-" * 83)
    for row in rows:
        print(
            f" {row['case']:<30} {row['algorithm']:<18} {row['steps']:>6} "
            f"{row['initial_ms']:>12.4f} {row['reroute_ms']:>14.4f}"
        )
    print(" " + "-" * 83)
    print(f" Total scenario: {len(rows)}")
    print("----------------------------------------------------------------------")


if __name__ == "__main__":
    main(sys.argv[1:])
