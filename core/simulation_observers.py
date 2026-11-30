from typing import Any, Dict

from config.settings import OUTPUT_DIR
from core.base_algorithm import BaseGraphAlgorithm
from core.simulation_runner import RerouteResult, SimulationObserver, SimulationResult
from core.visualizer import SimpleGraphVisualizer

class ConsoleReportObserver(SimulationObserver):

    @staticmethod
    def format_color_groups(color_map):
        """Mengelompokkan node berdasarkan warna."""
        if not color_map:
            return "Tidak ada data pewarnaan."

        groups = {}

        for node, color in color_map.items():
            groups.setdefault(color, []).append(node)

        lines = []
        for color, nodes in sorted(groups.items()):
            lines.append(f"  Warna {color}: {sorted(nodes)}")

        return "\n".join(lines)

    def on_initial_route(self, result: SimulationResult) -> None:
        print(f"=== RUNNING SIMULATION: {result.metadata['title']} ===")
        print(f"Algorithm: {result.algorithm_name}")

        if result.initial_colors is not None:
            print("\n=== PEWARNAAN AWAL ===")
            print(f"Jumlah warna: {len(set(result.initial_colors.values()))}")
            print(self.format_color_groups(result.initial_colors))
        else:
            print(
                f"-> Rute Awal: {result.initial_path} "
                f"(Cost: {result.initial_cost})"
            )

    def on_reroute(self, result: SimulationResult, reroute: RerouteResult) -> None:
        print(f"\n[EVENT INJECTED] {reroute.description}")

        if reroute.color_map is not None:
            print("\n=== HASIL PEWARNAAN SETELAH EVENT ===")
            print(f"Jumlah warna: {len(set(reroute.color_map.values()))}")
            print(self.format_color_groups(reroute.color_map))
        else:
            print(
                f"-> Rute Baru: {reroute.path} "
                f"(Cost: {reroute.cost})"
            )

    def on_event_skipped(self, result: SimulationResult, event: Dict[str, Any]) -> None:
        print(
            f"\n[EVENT SKIPPED] {event.get('type')} "
            f"tidak didukung oleh {result.algorithm_name}."
        )




class VisualizerSnapshotObserver(SimulationObserver):
    def __init__(
        self,
        graph: Any,
        save_images: bool = False,
        filename_prefix: str = "snapshot",
    ):
        self.visualizer = SimpleGraphVisualizer(graph)
        self.save_images = save_images
        self.filename_prefix = filename_prefix
        self.save_dir = OUTPUT_DIR
        self.event_counter = 0

        if self.save_images:
            self.save_dir.mkdir(parents=True, exist_ok=True)

    def on_initial_route(self, result: SimulationResult) -> None:
        color_map = getattr(result, "initial_colors", None)
        label_prefix = "Alokasi Gelombang" if color_map else "Rute Awal"

        save_path = None
        if self.save_images:
            save_path = str(
                self.save_dir / f"{self.filename_prefix}_initial.png"
            )

        self.visualizer.draw_snapshot(
            title=(
                f"Kondisi Normal - {result.metadata['title']}\n"
                f"Alokasi Gelombang: "
                f"{len(set(color_map.values())) if color_map is not None else result.initial_cost}"
            ),
            active_path=result.initial_path,
            color_map=color_map,
            save_path=save_path,
        )

    def on_reroute(
        self,
        result: SimulationResult,
        reroute: RerouteResult
    ) -> None:
        self.event_counter += 1

        color_map = getattr(reroute, "color_map", None)
        label_prefix = "Alokasi Baru" if color_map else "Rute Baru"

        save_path = None
        if self.save_images:
            save_path = str(
                self.save_dir /
                f"{self.filename_prefix}_event_{self.event_counter}.png"
            )

        self.visualizer.draw_snapshot(
            title=(
                f"Event: {reroute.description}\n"
                f"Alokasi Gelombang: "
                f"{len(set(color_map.values())) if color_map is not None else reroute.cost}"
            ),
            active_path=reroute.path,
            highlighted_edge=reroute.target_edge,
            color_map=color_map,
            save_path=save_path,
        )

class TraceExportObserver(SimulationObserver):

    def __init__(self, solver: BaseGraphAlgorithm):
        self.solver = solver

    def on_complete(self, result: SimulationResult) -> None:
        filename = f"output_{result.metadata['case_id']}.json"
        saved_path = self.solver.export_trace_json(
            filename,
            metadata={**result.metadata, "algorithm": result.algorithm_name},
        )
        print(f"\n[SUCCESS] Quantitative Trace Log exported to: {saved_path}")