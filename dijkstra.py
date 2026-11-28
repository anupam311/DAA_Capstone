import heapq

def dijkstra(graph, source):
    if source not in graph:
        raise ValueError("Source location does not exist.")

    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}

    distances[source] = 0
    priority_queue = [(0, source)]

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_distance > distances[current_node]:
            continue

        for neighbor, weight in graph[current_node]:
            if weight < 0:
                raise ValueError("Dijkstra cannot process negative weights.")

            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbor)
                )

    return distances, previous


def reconstruct_path(previous, source, destination):
    if destination not in previous or source not in previous:
        return []

    path = []
    current = destination

    while current is not None:
        path.append(current)

        if current == source:
            break

        current = previous[current]

    if not path or path[-1] != source:
        return []

    path.reverse()
    return path


def shortest_path(graph, source, destination):
    distances, previous = dijkstra(graph, source)

    path = reconstruct_path(previous, source, destination)

    return {
        "source": source,
        "destination": destination,
        "distance": distances[destination],
        "path": path
    }
