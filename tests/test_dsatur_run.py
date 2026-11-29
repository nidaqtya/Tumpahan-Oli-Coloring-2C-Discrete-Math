import sys
from pathlib import Path

# Mengambil lokasi folder utama proyek
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from cases.scenario_loader import ScenarioLoader
from algorithms.coloring.dsatur import DSATURColoring


# 1. Memuat data graf dari file YAML
scenario = ScenarioLoader(
    "cases/scenarios/case_oli_sukabumi.yaml"
)

model = scenario.build_graph_model()


# 2. Menjalankan algoritma DSATUR
solver = DSATURColoring(model)
result = solver.run()


# 3. Mengecek validitas hasil pewarnaan
conflicts = [
    (u, v)
    for u, v in model.nx_graph.edges()
    if result[u] == result[v]
]

is_valid = len(conflicts) == 0


# 4. Mengelompokkan simpul berdasarkan warna
color_names = {
    0: "Merah",
    1: "Biru",
    2: "Kuning"
}


# 5. Menampilkan hasil
print("\n=== HASIL GRAPH COLORING DSATUR ===")
print("Jumlah simpul:", len(result))
print("Jumlah sisi konflik:", model.nx_graph.number_of_edges())
print("Jumlah warna:", len(set(result.values())))
print("Konflik warna:", conflicts)
print("Valid:", is_valid)

print("\nPembagian warna:")

for color in sorted(set(result.values())):
    nodes = [
        f"V{node}"
        for node in sorted(result)
        if result[node] == color
    ]

    print(f"{color_names[color]}: {nodes}")
