from typing import Dict, Optional

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Patch


class SimpleGraphVisualizer:

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        self.pos = nx.get_node_attributes(graph, "pos")
        if not self.pos:
            self.pos = nx.spring_layout(graph)

    def draw_snapshot(
        self,
        title: str,
        active_path=None,
        highlighted_edge=None,
        color_map: Optional[Dict[int, int]] = None,
        save_path: Optional[str] = None,
    ):
        """Menggambar snapshot kondisi graf (mendukung mode pathfinding & graph coloring)."""
        fig, ax = plt.subplots(figsize=(13, 6))
        ax.set_title(title, fontsize=11, fontweight="bold", pad=14, wrap=True)

        wave_palette = {
            0: "#DC2626",  # Merah: Gelombang 1
            1: "#2563EB",  # Biru: Gelombang 2
            2: "#FACC15",  # Kuning: Gelombang 3
            3: "#16A34A",  # Hijau: Cadangan
        }

        # 1. Tentukan warna simpul & highlight titik konflik jika ada
        highlight_node = None
        if highlighted_edge and highlighted_edge[0] == highlighted_edge[1]:
            highlight_node = highlighted_edge[0]

        if color_map:
            node_colors = [
                wave_palette.get(color_map.get(node, 0), "#94A3B8")
                for node in self.graph.nodes()
            ]
        else:
            node_colors = "lightblue"

        edge_borders = [
            "#DC2626" if node == highlight_node else "#0F172A"
            for node in self.graph.nodes()
        ]
        border_widths = [
            3.2 if node == highlight_node else 1.8
            for node in self.graph.nodes()
        ]

        # 2. Gambar sisi graf (pisahkan jalan utama dan busur konflik kapasitas)
        main_edges = []
        bottom_arcs = []
        top_arcs = []

        for u, v in self.graph.edges():
            if isinstance(u, int) and isinstance(v, int) and abs(u - v) > 1:
                if (u, v) in {(5, 8), (8, 5), (10, 12), (12, 10)}:
                    top_arcs.append((u, v))
                else:
                    bottom_arcs.append((u, v))
            else:
                main_edges.append((u, v))

        is_coloring = bool(color_map)

        if main_edges:
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=main_edges,
                ax=ax,
                edge_color="#334155" if is_coloring else "gray",
                width=2.0 if is_coloring else 1.5,
                arrows=not is_coloring,
                arrowsize=15,
            )

        if bottom_arcs:
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=bottom_arcs,
                ax=ax,
                edge_color="#D97706" if is_coloring else "gray",
                width=2.0 if is_coloring else 1.5,
                arrows=True,
                arrowstyle="-" if is_coloring else "-|>",
                connectionstyle="arc3,rad=0.55",
            )

        if top_arcs:
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=top_arcs,
                ax=ax,
                edge_color="#D97706" if is_coloring else "gray",
                width=2.0 if is_coloring else 1.5,
                arrows=True,
                arrowstyle="-" if is_coloring else "-|>",
                connectionstyle="arc3,rad=-0.55",
            )

        if not is_coloring:
            edge_labels = nx.get_edge_attributes(self.graph, "weight")
            nx.draw_networkx_edge_labels(
                self.graph, self.pos, edge_labels=edge_labels, ax=ax, font_size=8
            )

        # 3. Highlight sisi konflik baru (misal (7, 10) saat Gg. Jaksa tutup)
        if highlighted_edge and highlighted_edge[0] != highlighted_edge[1]:
            u, v = highlighted_edge
            rad = 0.65 if (isinstance(u, int) and isinstance(v, int) and abs(u - v) > 1) else 0.0
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=[highlighted_edge],
                ax=ax,
                edge_color="#DC2626",
                width=3.2,
                style="dashed" if is_coloring else "solid",
                arrows=True,
                arrowstyle="-" if is_coloring else "-|>",
                arrowsize=20,
                connectionstyle=f"arc3,rad={rad}",
            )

        # 4. Highlight rute hanya untuk mode pathfinding (bukan graph coloring)
        if not is_coloring and active_path and len(active_path) > 1:
            path_edges = list(zip(active_path[:-1], active_path[1:]))
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=path_edges,
                ax=ax,
                edge_color="green",
                width=4,
                arrows=True,
                arrowsize=20,
            )

        # 5. Gambar simpul dan label nama titik
        nx.draw_networkx_nodes(
            self.graph,
            self.pos,
            ax=ax,
            node_size=780,
            node_color=node_colors,
            edgecolors=edge_borders,
            linewidths=border_widths,
        )

        for node, data in self.graph.nodes(data=True):
            x, y = self.pos[node]
            color_idx = color_map.get(node, 0) if color_map else -1
            txt_color = "#FFFFFF" if color_idx in {0, 1} else "#0F172A"
            node_title = f"V{node}" if is_coloring else str(node)

            ax.text(
                x,
                y,
                node_title,
                fontsize=9.5,
                fontweight="bold",
                color=txt_color,
                ha="center",
                va="center",
                zorder=5,
            )

            raw_label = data.get("label", "")
            short_label = raw_label.split(" - ", 1)[-1] if " - " in raw_label else raw_label
            if short_label:
                ax.text(
                    x,
                    y - 0.52,
                    short_label,
                    fontsize=7.2,
                    color="#1E293B",
                    ha="center",
                    va="top",
                )

        # 6. Tambahkan legenda gelombang warna pada mode graph coloring
        if is_coloring:
            used_colors = sorted(set(color_map.values()))
            wave_names = {
                0: "Merah: Gelombang 1 (Warna 0)",
                1: "Biru: Gelombang 2 (Warna 1)",
                2: "Kuning: Gelombang 3 (Warna 2)",
                3: "Hijau: Gelombang 4 (Warna 3)",
            }
            legend_handles = [
                Patch(
                    facecolor=wave_palette.get(c, "#94A3B8"),
                    edgecolor="#0F172A",
                    label=wave_names.get(c, f"Gelombang {c + 1}"),
                )
                for c in used_colors
            ]
            ax.legend(handles=legend_handles, loc="upper right", fontsize=8.5, framealpha=0.95)

        ax.margins(0.12)
        ax.axis("off")
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
            print(f"[SUCCESS] Gambar disimpan: {save_path}")

        plt.show()
        plt.close(fig)