from typing import Any, Dict

from algorithms.registry import AlgorithmRegistry
from core.base_algorithm import BaseGraphAlgorithm
from core.graph_model import SpatialGraphModel


class GreedyColoring(BaseGraphAlgorithm):
    """Algoritma Dasar Pewarnaan Graf (Greedy Approach)."""
    SUPPORTED_EVENT_TYPES = frozenset({
        "CONFLICT_NODE_TRIGGER",
        "ADD_CONFLICT_EDGE",
    })

    def __init__(self, model: SpatialGraphModel):
        super().__init__(model)
        self.colors = {}

    def get_neighbors(self, node):
        """Mengambil seluruh tetangga dua arah (masuk dan keluar)."""
        if self.graph.is_directed():
            neighbors = set(self.graph.successors(node))
            neighbors.update(self.graph.predecessors(node))
            return neighbors
        return set(self.graph.neighbors(node))

    def run(self, start_node: int = None, goal_node: int = None) -> dict:
        nodes = sorted(self.graph.nodes())
        self.colors = {node: None for node in nodes}

        self.log_step(
            event_type="INITIALIZATION",
            state_mutations={
                "total_nodes": len(nodes),
                "colors": self.colors.copy(),
            },
        )

        for node in nodes:
            neighbor_colors = {
                self.colors[neighbor]
                for neighbor in self.get_neighbors(node)
                if self.colors.get(neighbor) is not None
            }

            color = 0
            while color in neighbor_colors:
                color += 1

            self.colors[node] = color

            self.log_step(
                event_type="COLOR_ASSIGNED",
                state_mutations={
                    "current_node": node,
                    "assigned_color": color,
                    "neighbor_colors": sorted(neighbor_colors),
                    "colors": self.colors.copy(),
                },
            )

        return self.colors

    def handle_dynamic_event(self, event_data: Dict[str, Any]):
        event_type = event_data.get("type")

        if event_type == "CONFLICT_NODE_TRIGGER":
            target_node = event_data["target_node"]

            if target_node not in self.graph:
                raise ValueError(f"Node {target_node} tidak ditemukan.")

            self.log_step(
                event_type="CONFLICT_NODE_TRIGGER",
                state_mutations={
                    "target_node": target_node,
                    "description": event_data.get("description", ""),
                },
            )

            return self.colors

        elif event_type == "ADD_CONFLICT_EDGE":
            edge = event_data.get("target_edge") or event_data.get("edge")
            if edge is not None:
                u, v = edge
            else:
                u = event_data["from"]
                v = event_data["to"]

            if u not in self.graph or v not in self.graph:
                raise ValueError(f"Node pada edge ({u}, {v}) tidak ditemukan.")

            weight = event_data.get("new_weight", event_data.get("weight", 1.0))
            capacity = event_data.get("capacity")

            self.model.add_weighted_edge(
                u=u,
                v=v,
                weight=weight,
                capacity=capacity,
            )

            self.log_step(
                event_type="ADD_CONFLICT_EDGE",
                state_mutations={
                    "from": u,
                    "to": v,
                    "weight": weight,
                    "capacity": capacity,
                    "description": event_data.get("description", ""),
                },
            )

            return self.run()

        else:
            raise ValueError(f"Jenis event tidak dikenali: {event_type}")


AlgorithmRegistry.register("greedy", GreedyColoring)
AlgorithmRegistry.register_alias("greedy_coloring", "greedy")
