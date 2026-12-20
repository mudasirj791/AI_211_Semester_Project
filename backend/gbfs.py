
import heapq

def gbfs(graph, start, destination, heuristic):

    priority_queue = [(heuristic[start], start)]

    visited = set()
    discovered = {start}

    parent = {start: None}
    explored = []

    while priority_queue:

        current_h, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == destination:
            break

        for neighbour, distance in graph[current]:

            if neighbour not in visited and neighbour not in discovered:

                discovered.add(neighbour)
                parent[neighbour] = current

                heapq.heappush(
                    priority_queue,
                    (heuristic[neighbour], neighbour)
                )

    if destination not in visited:
        return None, explored

    # Reconstruct path
    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()

    return path, explored
