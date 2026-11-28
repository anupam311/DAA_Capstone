
def build_graph(locations, roads, directed=False):
    """
    locations: list of location IDs
    roads: list of (source, destination, distance)
    """

    graph = {location: [] for location in locations}

    for source, destination, distance in roads:
        if source not in graph or destination not in graph:
            raise ValueError("Road references an unknown location.")

        if distance < 0:
            raise ValueError("Road distance cannot be negative.")

        graph[source].append((destination, distance))

        if not directed:
            graph[destination].append((source, distance))

    return graph
