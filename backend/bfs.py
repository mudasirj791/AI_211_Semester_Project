
from collections import deque

def bfs(graph, start, destination):

    queue = deque([start])

    visited = set()
    visited.add(start)

    parent = {start: None}

    explored = []

    while queue:

        current = queue.popleft()
        explored.append(current)

        # Check whether destination is reached
        if current == destination:
            break

        # Explore neighbours
        for neighbour, distance in graph[current]:

            if neighbour not in visited:

                visited.add(neighbour)
                parent[neighbour] = current
                queue.append(neighbour)

    # Destination not found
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
