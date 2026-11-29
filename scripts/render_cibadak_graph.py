import os
import yaml
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D


def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def render_graph(data: dict, output_path: str, dynamic_edge=None) -> None:
    G = nx.DiGraph()
    pos = {}
    node_labels = {}

    for node in data["nodes"]:
        nid = node["id"]
        G.add_node(nid)
        pos[nid] = tuple(node["pos"])
        node_labels[nid] = f"V{nid}"

    main_edges = []
    bottom_conflicts = []  # (3, 5) dan (8, 10) melengkung ke bawah
    top_conflicts = []     # (5, 8) dan (10, 12) / (9, 12) melengkung ke atas

    for edge in data["edges"]:
        u, v = edge["from"], edge["to"]
        G.add_edge(u, v)
        if edge.get("weight", 1.0) > 1.0:
            cap = edge.get("capacity", 450)
            if u >= 5 and (u, v) != (8, 10):
                top_conflicts.append((u, v, cap))
            else:
                bottom_conflicts.append((u, v, cap))
        else:
            main_edges.append((u, v))

    fig, ax = plt.subplots(figsize=(14, 6.5))

    # 1. Gambar 11 sisi jalan utama (garis lurus abu-abu gelap)
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=main_edges,
        ax=ax,
        edge_color="#334155",
        width=2.2,
        arrows=False,
    )

    # 2A. Gambar 2 sisi konflik lengkung bawah: (3, 5) dan (8, 10)
    if bottom_conflicts:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=[(u, v) for u, v, _ in bottom_conflicts],
            ax=ax,
            edge_color="#D97706",
            width=2.2,
            arrows=True,
            arrowstyle="-",
            connectionstyle="arc3,rad=0.45",
        )
        for u, v, cap in bottom_conflicts:
            mx = (pos[u][0] + pos[v][0]) / 2
            my = min(pos[u][1], pos[v][1]) - 1.95
            ax.text(
                mx,
                my,
                f"C = {int(cap)}",
                fontsize=8.5,
                fontweight="bold",
                color="#B45309",
                ha="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#FEF3C7", ec="#F59E0B", lw=0.8),
            )

    # 2B. Gambar 2 sisi konflik lengkung atas: (5, 8) dan (10, 12)
    if top_conflicts:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=[(u, v) for u, v, _ in top_conflicts],
            ax=ax,
            edge_color="#D97706",
            width=2.2,
            arrows=True,
            arrowstyle="-",
            connectionstyle="arc3,rad=-0.42",
        )
        for u, v, cap in top_conflicts:
            mx = (pos[u][0] + pos[v][0]) / 2
            offset_y = 2.25 if u == 5 else 1.65
            my = max(pos[u][1], pos[v][1]) + offset_y
            ax.text(
                mx,
                my,
                f"C = {int(cap)}",
                fontsize=8.5,
                fontweight="bold",
                color="#B45309",
                ha="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#FEF3C7", ec="#F59E0B", lw=0.8),
            )

    # 3. Gambar sisi konflik dinamis t = 15 menit jika aktif
    if dynamic_edge is not None:
        du, dv = dynamic_edge
        G.add_edge(du, dv)
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=[(du, dv)],
            ax=ax,
            edge_color="#DC2626",
            width=2.5,
            style="dashed",
            arrows=True,
            arrowstyle="-",
            connectionstyle="arc3,rad=0.62",
        )
        dmx = (pos[du][0] + pos[dv][0]) / 2 - 1.2
        dmy = min(pos[du][1], pos[dv][1]) - 3.35
        ax.text(
            dmx,
            dmy,
            f"Konflik Baru ({du}, {dv})\nGg. Jaksa Tutup (t = 15 mnt)",
            fontsize=8.5,
            fontweight="bold",
            color="#B91C1C",
            ha="center",
            bbox=dict(boxstyle="round,pad=0.25", fc="#FEE2E2", ec="#EF4444", lw=0.9),
        )

    # 4. Gambar 12 simpul V1 - V12
    nx.draw_networkx_nodes(
        G,
        pos,
        ax=ax,
        node_size=750,
        node_color="#1D4ED8",
        edgecolors="#FFFFFF",
        linewidths=2.0,
    )
    nx.draw_networkx_labels(
        G,
        pos,
        labels=node_labels,
        ax=ax,
        font_size=10,
        font_weight="bold",
        font_color="#FFFFFF",
    )

    # Anotasi titik penting sesuai peta VERSI 3
    ax.text(pos[1][0], pos[1][1] + 0.9, "Simpang Ratu (Start)", fontsize=8.5, ha="center", color="#1E293B")
    ax.annotate(
        "Ramayana\n(W_waktu: 20m | P: 40.0)",
        xy=(pos[9][0], pos[9][1] + 0.35),
        xytext=(pos[9][0] - 0.8, pos[9][1] + 1.55),
        fontsize=8.0,
        fontweight="bold",
        color="#1E293B",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.22", fc="#F8FAFC", ec="#475569", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
    )
    ax.text(pos[12][0], pos[12][1] - 0.95, "Raya Bogor (Goal)", fontsize=8.5, ha="center", color="#1E293B")

    total_edges = len(main_edges) + len(bottom_conflicts) + len(top_conflicts)
    legend_items = [
        Line2D([0], [0], color="#334155", lw=2.2, label="Ketetanggaan Ruas Utama (11 Sisi)"),
        Line2D([0], [0], color="#D97706", lw=2.2, label="Konflik Kapasitas Jalur Alternatif (4 Sisi)"),
    ]
    title = f"Topologi Graf Konflik Cibadak — Kondisi Awal (t = 0 menit, 12 Simpul & {total_edges} Sisi)"

    if dynamic_edge is not None:
        legend_items.append(
            Line2D([0], [0], color="#DC2626", lw=2.5, ls="--", label=f"Sisi Konflik Dinamis t = 15 menit ({total_edges + 1} Sisi)")
        )
        title = "Topologi Graf Konflik Cibadak — Gangguan Dinamis (t = 15 menit, Penutupan Gg. Jaksa)"

    ax.set_title(title, fontsize=12, fontweight="bold", pad=14)
    ax.legend(handles=legend_items, loc="upper right", framealpha=0.95, fontsize=9)
    ax.set_xlim(-3, 59)
    ax.set_ylim(-7.5, 7.2)
    ax.axis("off")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Berhasil disimpan: {output_path}")


if __name__ == "__main__":
    yaml_path = "cases/scenarios/case_oli_sukabumi.yaml"
    scenario = load_yaml(yaml_path)

    # Render graf awal (t = 0 menit, 12 simpul & 15 sisi)
    render_graph(scenario, "docs/graf_cibadak_t0_awal.png", dynamic_edge=None)

    # Ambil target_edge dari event ADD_CONFLICT_EDGE untuk graf t = 15 menit
    dyn_edge = (7, 10)
    for ev in scenario.get("execution_plan", {}).get("events", []):
        if ev.get("type") == "ADD_CONFLICT_EDGE":
            if "target_edge" in ev:
                dyn_edge = tuple(ev["target_edge"])
            elif "from" in ev and "to" in ev:
                dyn_edge = (ev["from"], ev["to"])
            break

    render_graph(scenario, "docs/graf_cibadak_t15_dinamis.png", dynamic_edge=dyn_edge)