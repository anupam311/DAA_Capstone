from pathlib import Path

from parcel import load_parcels, load_locations
from sorting import merge_sort_parcels, quick_sort_parcels
from knapsack import zero_one_knapsack
from graph import build_graph
from dijkstra import shortest_path, dijkstra
from tsp import build_distance_matrix, nearest_neighbor_tsp


BASE_DIR = Path(__file__).resolve().parent
PARCEL_FILE = BASE_DIR / "data" / "parcels.json"
LOCATION_FILE = BASE_DIR / "data" / "locations.json"


def display_parcels(parcels):
    print("\nID       Priority   Value   Weight   Destination")
    print("-" * 58)

    for parcel in parcels:
        print(
            f"{parcel['id']:<8} "
            f"{parcel['priority']:<10} "
            f"{parcel['value']:<7} "
            f"{parcel['weight']:<8} "
            f"{parcel['destination']}"
        )


def run_planner():
    print("=" * 60)
    print("             MINI-COURIER PLANNER")
    print("=" * 60)

    # STEP 1: Load data
    parcels, capacity = load_parcels(PARCEL_FILE)
    hub, locations, roads = load_locations(LOCATION_FILE)

    for parcel in parcels:
        if parcel["destination"] not in locations:
            raise ValueError(
                f"Unknown destination for parcel {parcel['id']}: "
                f"{parcel['destination']}"
            )

    print("\nCOURIER DETAILS")
    print(f"Starting Hub       : {hub}")
    print(f"Maximum Capacity   : {capacity}")
    print(f"Total Parcels      : {len(parcels)}")
    print(f"Delivery Locations : {len(locations) - 1}")

    # STEP 2: Compare sorting algorithms
    print("\n" + "=" * 60)
    print("1. PARCEL PRIORITIZATION")
    print("=" * 60)

    merge_result, merge_count = merge_sort_parcels(parcels)
    quick_result, quick_count = quick_sort_parcels(parcels)

    print("\nMERGE SORT RESULT")
    display_parcels(merge_result)
    print(f"Comparisons: {merge_count}")

    print("\nQUICK SORT RESULT")
    display_parcels(quick_result)
    print(f"Comparisons: {quick_count}")

    if merge_count < quick_count:
        print("\nFewer comparisons: Merge Sort")
    elif quick_count < merge_count:
        print("\nFewer comparisons: Quick Sort")
    else:
        print("\nBoth algorithms used the same number of comparisons.")

    # STEP 3: Select parcels using 0/1 Knapsack
    print("\n" + "=" * 60)
    print("2. PARCEL SELECTION - 0/1 KNAPSACK")
    print("=" * 60)

    knapsack_result = zero_one_knapsack(merge_result, capacity)

    selected_parcels = knapsack_result["selected_parcels"]

    print("\nSELECTED PARCELS")
    display_parcels(selected_parcels)

    print(f"\nTotal Selected Weight : {knapsack_result['total_weight']}")
    print(f"Total Selected Value  : {knapsack_result['total_value']}")
    print(f"Unused Capacity       : {knapsack_result['unused_capacity']}")

    # STEP 4: Build delivery graph
    print("\n" + "=" * 60)
    print("3. DELIVERY ROUTE PLANNING")
    print("=" * 60)

    graph = build_graph(locations, roads)

    # Get unique destinations of selected parcels.
    destinations = sorted(
        {parcel["destination"] for parcel in selected_parcels},
        key=str
    )

    route_locations = [hub] + [
        destination for destination in destinations
        if destination != hub
    ]

    print("\nSELECTED DELIVERY DESTINATIONS")
    print(route_locations)

    # STEP 5: Demonstrate Dijkstra
    print("\nSHORTEST PATHS FROM HUB")

    distances, _ = dijkstra(graph, hub)

    for destination in destinations:
        result = shortest_path(graph, hub, destination)

        print(
            f"{hub} -> {destination}: "
            f"{result['path']} | Distance: {result['distance']}"
        )

    # STEP 6: Nearest Neighbor TSP
    if len(route_locations) > 1:
        distance_matrix = build_distance_matrix(
            graph, route_locations
        )

        tsp_result = nearest_neighbor_tsp(
            distance_matrix, hub
        )

        print("\nNEAREST NEIGHBOR DELIVERY ROUTE")
        print(" -> ".join(tsp_result["route"]))
        print(f"Total Route Distance: {tsp_result['total_distance']}")
    else:
        print("\nNo delivery destinations selected.")
        print(f"Route: {hub}")
        print("Total Route Distance: 0")

    # STEP 7: Final report
    print("\n" + "=" * 60)
    print("4. FINAL COURIER PLANNING REPORT")
    print("=" * 60)

    print(f"Total Parcels Available : {len(parcels)}")
    print(f"Parcels Selected        : {len(selected_parcels)}")
    print(f"Courier Capacity        : {capacity}")
    print(f"Weight Used             : {knapsack_result['total_weight']}")
    print(f"Total Parcel Value      : {knapsack_result['total_value']}")

    if len(route_locations) > 1:
        print(f"Delivery Route          : {' -> '.join(tsp_result['route'])}")
        print(f"Total Route Distance    : {tsp_result['total_distance']}")

    print("\nPlanning completed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    try:
        run_planner()
    except (ValueError, KeyError, FileNotFoundError) as error:
        print(f"\nPlanner Error: {error}")
