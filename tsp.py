from dijkstra import dijkstra

def build_distance_matrix(graph, locations):
    distance_matrix = {}

    for source in locations:
        distances, _ = dijkstra(graph, source)
        distance_matrix[source] = {}

        for destination in locations:
            distance_matrix[source][destination] = distances[destination]

    return distance_matrix


def nearest_neighbor_tsp(distance_matrix, start):
    if start not in distance_matrix:
        raise ValueError("Starting location does not exist.")

    locations = list(distance_matrix.keys())

    if any(
        location not in distance_matrix[location]
        for location in locations
    ):
        raise ValueError("Invalid distance matrix.")

    unvisited = set(locations)
    unvisited.remove(start)

    route = [start]
    total_distance = 0
    current = start

    while unvisited:
        candidates = [
            (distance_matrix[current][location], str(location), location)
            for location in unvisited
        ]

        distance, _, nearest = min(candidates)

        if distance == float("inf"):
            raise ValueError(
                "Not all delivery locations are reachable."
            )

        total_distance += distance
        route.append(nearest)
        unvisited.remove(nearest)
        current = nearest

    # Return to the starting hub.
    return_distance = distance_matrix[current][start]

    if return_distance == float("inf"):
        raise ValueError("Cannot return to the starting location.")

    total_distance += return_distance
    route.append(start)

    return {
        "route": route,
        "total_distance": total_distance,
        "locations_visited": len(locations)
    }
