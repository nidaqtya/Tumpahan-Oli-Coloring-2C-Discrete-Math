from typing import Any, Dict, List, Tuple
import networkx as nx


class SpatialGraphModel:
    """Wrapper untuk NetworkX Graph yang menyediakan abstraksi operasi spasial."""

    def __init__(self, nx_graph: nx.Graph = None, directed: bool = True):
        if nx_graph is not None:
            self._graph = nx_graph
        elif directed:
            self._graph = nx.DiGraph()
        else:
            self._graph = nx.Graph()

    @property
    def nx_graph(self) -> nx.Graph:
        """Mengembalikan objek asli NetworkX Graph."""
        return self._graph

    def add_spatial_node(self, node_id: int, label: str = "", pos: Tuple[float, float] = (0.0, 0.0)):
        """Menambahkan node dengan metadata spasial dan label."""
        self._graph.add_node(node_id, label=label, pos=tuple(pos))

    def add_weighted_edge(self, u: int, v: int, weight: float, capacity: float = None):
        """Menambahkan edge dengan bobot dan kapasitas."""
        self._graph.add_edge(u, v, weight=weight, capacity=capacity)

    def update_edge_weight(self, u: int, v: int, new_weight: float) -> float:
        """Mengubah bobot edge dan mengembalikan bobot lama (old weight)."""
        if not self._graph.has_edge(u, v):
            raise KeyError(f"Edge ({u}, {v}) tidak ditemukan dalam graf.")

        old_weight = self._graph[u][v].get("weight", 1.0)
        self._graph[u][v]["weight"] = new_weight
        return old_weight

    def get_node_label(self, node_id: int) -> str:
        """Helper membumi untuk mendapatkan nama tempat dari label node."""
        data = self._graph.nodes.get(node_id, {})
        label = data.get("label", "")
        return f"{node_id} ({label})" if label else f"Node_{node_id}"

    def get_positions(self) -> Dict[int, Tuple[float, float]]:
        """Mengambil seluruh koordinat spasial node dari atribut 'pos'."""
        return nx.get_node_attributes(self._graph, "pos")

    def get_topology_dict(self) -> Dict[str, Any]:
        """Ekstraksi struktur topologi awal untuk keperluan logging/JSON export."""
        return {
            "nodes": [
                {
                    "id": n,
                    "label": d.get("label", ""),
                    "pos": list(d.get("pos", [0, 0])),
                }
                for n, d in self._graph.nodes(data=True)
            ],
            "edges": [
                {
                    "from": u,
                    "to": v,
                    "weight": d.get("weight", 1.0),
                    "capacity": d.get("capacity")
                }
                for u, v, d in self._graph.edges(data=True)
            ],
        }
