
from pathlib import Path

from algorithms.registry import AlgorithmRegistry
from config.settings import DEFAULT_YAML_SCENARIO
from scripts.run_simulation import run_single
from cases.scenario_loader import ScenarioLoader
from scripts.run_benchmark import compare_algorithms

def show_graph_data(scenario_path):
    loader = ScenarioLoader(scenario_path)
    graph_model = loader.build_graph_model()
    graph = graph_model.nx_graph

    print("\n" + "=" * 50)
    print("               DATA GRAF TUMPAHAN OLI")
    print("=" * 50)

    print(f"Jumlah simpul (Vertex) : {graph.number_of_nodes()}")
    print(f"Jumlah sisi (Edge)     : {graph.number_of_edges()}")

    print("\n--- DAFTAR SIMPUL ---")

    for node, data in graph.nodes(data=True):
        label = data.get("label", f"Node_{node}")
        print(f"{node}: {label}")

    print("\n--- DAFTAR SISI DAN BOBOT ---")

    for u, v, data in graph.edges(data=True):
        weight = data.get("weight", 1.0)
        capacity = data.get("capacity", "Tidak tersedia")

        print(
            f"{u} -- {v} | "
            f"Bobot konflik: {weight} | "
            f"Kapasitas: {capacity}"
        )

    print("=" * 50)

def show_menu():
    print("\n" + "=" * 45)
    print("              TUGAS BESAR MATDIS")
    print("         PEWARNAAN GRAF TUMPAHAN OLI")
    print("=" * 45)
    print("1. Lihat data graf dan bobot")
    print("2. Jalankan Greedy Coloring")
    print("3. Jalankan DSATUR")
    print("4. Bandingkan Greedy vs DSATUR")
    print("5. Simpan semua gambar PNG")
    print("0. Keluar")
    print("=" * 45)


def main():
    AlgorithmRegistry.register_coloring_algorithms()

    scenario_path = Path(DEFAULT_YAML_SCENARIO)

    while True:
        show_menu()
        choice = input("Pilih menu: ").strip()

        if choice == "1":
            show_graph_data(scenario_path)

        elif choice == "2":
            run_single(scenario_path, "greedy")

        elif choice == "3":
            run_single(scenario_path, "dsatur")

        elif choice == "4":
            compare_algorithms(scenario_path)

        elif choice == "5":
            print("\n=== MENYIMPAN VISUALISASI GREEDY DAN DSATUR ===")

            print("\n[1/2] Menjalankan Greedy...")
            run_single(scenario_path, "greedy", save_images=True)

            print("\n[2/2] Menjalankan DSATUR...")
            run_single(scenario_path, "dsatur", save_images=True)

            print("\n[SUCCESS] Proses penyimpanan visualisasi selesai!")
            print("Lokasi penyimpanan: folder output/")

        elif choice == "0":
            print("\nProgram selesai. Terima kasih!")
            break

        else:
            print("\nPilihan tidak valid. Silakan coba lagi.")


if __name__ == "__main__":
    main()
