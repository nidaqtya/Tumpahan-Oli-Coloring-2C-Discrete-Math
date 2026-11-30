
from algorithms.registry import AlgorithmRegistry
from core.base_algorithm import BaseGraphAlgorithm
from core.graph_model import SpatialGraphModel


class DSATURColoring(BaseGraphAlgorithm):
    """Algoritma Graph Coloring menggunakan metode DSATUR."""
    SUPPORTED_EVENT_TYPES = frozenset({
        "CONFLICT_NODE_TRIGGER",
        "ADD_CONFLICT_EDGE",
    })

    def __init__(self, model: SpatialGraphModel):
        super().__init__(model)
        self.colors = {}

    def get_neighbors(self, node):
        """Mengambil seluruh tetangga dengan memperhatikan arah graf."""
        if self.graph.is_directed():
            neighbors = set(self.graph.successors(node))
            neighbors.update(self.graph.predecessors(node))
            return neighbors

        return set(self.graph.neighbors(node))

    def get_saturation_degree(self, node):
        """Menghitung jumlah warna berbeda pada tetangga."""
        neighbor_colors = {
            self.colors[neighbor]
            for neighbor in self.get_neighbors(node)
            if self.colors.get(neighbor) is not None
        }

        return len(neighbor_colors)

    def get_degree(self, node):
        """Menghitung jumlah tetangga suatu simpul."""
        return len(self.get_neighbors(node))

    def get_available_color(self, node):
        """Mencari warna terkecil yang belum digunakan tetangga."""
        neighbor_colors = {
            self.colors[neighbor]
            for neighbor in self.get_neighbors(node)
            if self.colors.get(neighbor) is not None
        }

        color = 0

        while color in neighbor_colors:
            color += 1

        return color

    def run(self, start_node=None, goal_node=None):
        """Menjalankan proses pewarnaan graf menggunakan DSATUR."""
        nodes = sorted(self.graph.nodes())

        self.colors = {node: None for node in nodes}

        self.log_step(
            event_type="INITIALIZATION",
            state_mutations={
                "total_nodes": len(nodes),
                "colors": self.colors.copy()
            }
        )

        while any(color is None for color in self.colors.values()):
            uncolored_nodes = [
                node for node in nodes
                if self.colors[node] is None
            ]

            selected_node = max(
                uncolored_nodes,
                key=lambda node: (
                    self.get_saturation_degree(node),
                    self.get_degree(node),
                    -node
                )
            )

            saturation = self.get_saturation_degree(selected_node)
            degree = self.get_degree(selected_node)
            color = self.get_available_color(selected_node)

            self.colors[selected_node] = color

            self.log_step(
                event_type="COLOR_ASSIGNED",
                state_mutations={
                    "current_node": selected_node,
                    "saturation_degree": saturation,
                    "degree": degree,
                    "assigned_color": color,
                    "colors": self.colors.copy()
                }
            )

        return self.colors

    def handle_dynamic_event(self, event_data):
        """Menambahkan konflik baru dan menjalankan ulang DSATUR."""

        # Event pemicu konflik pada simpul tidak menambahkan sisi baru
        if event_data.get("type") == "CONFLICT_NODE_TRIGGER":
            return self.colors

        # Membaca sisi konflik dari beberapa kemungkinan format
        edge = event_data.get("target_edge") or event_data.get("edge")

        if edge is None and "from" in event_data and "to" in event_data:
            edge = (event_data["from"], event_data["to"])

        if edge is not None:
            u, v = edge

            if u not in self.graph or v not in self.graph:
                raise ValueError(
                    "Simpul konflik tidak ditemukan dalam graf."
                )

            weight = event_data.get(
                "new_weight",
                event_data.get("weight", 1.0)
            )

            self.model.add_weighted_edge(u, v, weight)

            # Jika graf berarah, tambahkan hubungan arah sebaliknya juga
            if self.graph.is_directed():
                self.model.add_weighted_edge(v, u, weight)

        return self.run()


# Registrasi algoritma ke AlgorithmRegistry
AlgorithmRegistry.register("dsatur", DSATURColoring)
AlgorithmRegistry.register_alias("weighted_dsatur", "dsatur")
