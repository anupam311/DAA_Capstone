import csv
import random
import statistics
import time
from pathlib import Path

import matplotlib.pyplot as plt

from sorting import merge_sort_parcels, quick_sort_parcels
from knapsack import zero_one_knapsack
from graph import build_graph
from dijkstra import dijkstra
from tsp import nearest_neighbor_tsp


BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"

RANDOM_SEED = 42
REPEATS = 3


def measure_runtime(function, repeats=REPEATS):
    """Return median execution time in milliseconds."""
    timings = []

    for _ in range(repeats):
        start = time.perf_counter()
        function()
        end = time.perf_counter()

        timings.append((end - start) * 1000)

    return statistics.median(timings)


def generate_parcels(size, rng):
    parcels = []

    for i in range(size):
        parcels.append({
            "id": f"P{i:05d}",
            "priority": rng.randint(1, 5),
            "value": rng.randint(100, 2000),
            "weight": rng.randint(1, 20),
            "destination": f"L{i}"
        })

    return parcels


def generate_connected_graph(size, rng):
    """Create a connected, undirected sparse graph."""
    locations = list(range(size))
    roads = []

    # A chain guarantees connectivity.
    for i in range(size - 1):
        roads.append((i, i + 1, rng.randint(1, 20)))

    # Add extra random roads.
    extra_edges = size * 2
    existing = {
        (min(u, v), max(u, v))
        for u, v, _ in roads
    }

    while extra_edges > 0:
        u = rng.randrange(size)
        v = rng.randrange(size)

        if u == v:
            continue

        edge = (min(u, v), max(u, v))

        if edge in existing:
            continue

        existing.add(edge)
        roads.append((u, v, rng.randint(1, 20)))
        extra_edges -= 1

    return build_graph(locations, roads)


def generate_distance_matrix(size, rng):
    """Generate a complete symmetric distance matrix for TSP."""
    matrix = {
        i: {j: 0 for j in range(size)}
        for i in range(size)
    }

    for i in range(size):
        for j in range(i + 1, size):
            distance = rng.randint(1, 100)
            matrix[i][j] = distance
            matrix[j][i] = distance

    return matrix


def benchmark_sorting(sizes, rng):
    results = []

    for size in sizes:
        parcels = generate_parcels(size, rng)

        merge_time = measure_runtime(
            lambda: merge_sort_parcels(parcels)
        )

        quick_time = measure_runtime(
            lambda: quick_sort_parcels(parcels)
        )

        results.append({
            "algorithm": "Merge Sort",
            "input_size": size,
            "runtime_ms": merge_time
        })

        results.append({
            "algorithm": "Quick Sort",
            "input_size": size,
            "runtime_ms": quick_time
        })

        print(
            f"Sorting | n={size} | "
            f"Merge={merge_time:.4f} ms | "
            f"Quick={quick_time:.4f} ms"
        )

    return results


def benchmark_knapsack(sizes, rng):
    results = []

    for size in sizes:
        parcels = generate_parcels(size, rng)
        capacity = size * 5

        runtime = measure_runtime(
            lambda: zero_one_knapsack(parcels, capacity)
        )

        results.append({
            "algorithm": "0/1 Knapsack",
            "input_size": size,
            "runtime_ms": runtime
        })

        print(
            f"Knapsack | n={size} | "
            f"Capacity={capacity} | "
            f"Time={runtime:.4f} ms"
        )

    return results


def benchmark_dijkstra(sizes, rng):
    results = []

    for size in sizes:
        graph = generate_connected_graph(size, rng)

        runtime = measure_runtime(
            lambda: dijkstra(graph, 0)
        )

        results.append({
            "algorithm": "Dijkstra",
            "input_size": size,
            "runtime_ms": runtime
        })

        print(
            f"Dijkstra | V={size} | "
            f"Time={runtime:.4f} ms"
        )

    return results


def benchmark_tsp(sizes, rng):
    results = []

    for size in sizes:
        distance_matrix = generate_distance_matrix(size, rng)

        runtime = measure_runtime(
            lambda: nearest_neighbor_tsp(distance_matrix, 0)
        )

        results.append({
            "algorithm": "Nearest Neighbor TSP",
            "input_size": size,
            "runtime_ms": runtime
        })

        print(
            f"TSP | Locations={size} | "
            f"Time={runtime:.4f} ms"
        )

    return results


def save_results(results):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULTS_DIR / "performance_results.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["algorithm", "input_size", "runtime_ms"]
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV results saved to: {output_file}")


def create_chart(results, algorithms, title, filename):
    plt.figure(figsize=(9, 5))

    for algorithm in algorithms:
        algorithm_results = [
            item for item in results
            if item["algorithm"] == algorithm
        ]

        algorithm_results.sort(key=lambda item: item["input_size"])

        sizes = [item["input_size"] for item in algorithm_results]
        times = [item["runtime_ms"] for item in algorithm_results]

        plt.plot(
            sizes,
            times,
            marker="o",
            label=algorithm
        )

    plt.title(title)
    plt.xlabel("Input Size")
    plt.ylabel("Execution Time (milliseconds)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    output_file = RESULTS_DIR / filename
    plt.savefig(output_file, dpi=150)
    plt.close()

    print(f"Chart saved to: {output_file}")


def run_performance_tests():
    rng = random.Random(RANDOM_SEED)

    print("=" * 60)
    print("       MINI-COURIER PLANNER - PERFORMANCE TESTING")
    print("=" * 60)
    print(f"Measurements per input size: {REPEATS}")
    print("Reported time: Median execution time")
    print()

    all_results = []

    all_results.extend(
        benchmark_sorting([100, 500, 1000, 2000], rng)
    )

    all_results.extend(
        benchmark_knapsack([20, 40, 80, 120], rng)
    )

    all_results.extend(
        benchmark_dijkstra([50, 100, 200, 400], rng)
    )

    all_results.extend(
        benchmark_tsp([10, 20, 40, 80, 160], rng)
    )

    save_results(all_results)

    create_chart(
        all_results,
        ["Merge Sort", "Quick Sort"],
        "Merge Sort vs Quick Sort Performance",
        "sorting_comparison.png"
    )

    create_chart(
        all_results,
        ["0/1 Knapsack"],
        "0/1 Knapsack Performance",
        "knapsack_performance.png"
    )

    create_chart(
        all_results,
        ["Dijkstra"],
        "Dijkstra Performance",
        "dijkstra_performance.png"
    )

    create_chart(
        all_results,
        ["Nearest Neighbor TSP"],
        "Nearest Neighbor TSP Performance",
        "tsp_performance.png"
    )

    print("\n" + "=" * 60)
    print("PERFORMANCE TESTING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    run_performance_tests()
