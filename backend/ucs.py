
import heapq


# Find the shortest path while avoiding selected nodes and edges
def shortest_path(graph, start, destination,
                  banned_nodes=None, banned_edges=None):

    if banned_nodes is None:
        banned_nodes = set()

    if banned_edges is None:
        banned_edges = set()

    priority_queue = [(0, start)]

    visited = set()
    parent = {start: None}
    cost_so_far = {start: 0}

    while priority_queue:

        current_cost, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)

        if current == destination:
            break

        for neighbour, distance in graph[current]:

            if neighbour in banned_nodes:
                continue

            if (current, neighbour) in banned_edges:
                continue

            new_cost = current_cost + distance

            if neighbour not in cost_so_far or new_cost < cost_so_far[neighbour]:

                cost_so_far[neighbour] = new_cost
                parent[neighbour] = current

                heapq.heappush(
                    priority_queue,
                    (new_cost, neighbour)
                )

    if destination not in visited:
        return None, float("inf")

    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()

    return path, cost_so_far[destination]


# Calculate the distance of a path
def path_distance(graph, path):

    total = 0

    for i in range(len(path) - 1):

        for neighbour, distance in graph[path[i]]:

            if neighbour == path[i + 1]:
                total += distance
                break

    return total


# Generate K shortest loop-free paths using Yen's algorithm
def k_shortest_paths(graph, start, destination, k=5):

    first_path, first_distance = shortest_path(
        graph, start, destination
    )

    if first_path is None:
        return []

    shortest_paths = [(first_path, first_distance)]

    candidate_paths = []
    seen_paths = {tuple(first_path)}

    for _ in range(1, k):

        previous_path = shortest_paths[-1][0]

        for i in range(len(previous_path) - 1):

            root_path = previous_path[:i + 1]
            spur_node = root_path[-1]

            banned_edges = set()

            # Remove edges that would reproduce an existing path
            for path, distance in shortest_paths:

                if (
                    len(path) > i
                    and path[:i + 1] == root_path
                ):
                    banned_edges.add(
                        (path[i], path[i + 1])
                    )

            # Prevent the spur path from revisiting root nodes
            banned_nodes = set(root_path[:-1])

            spur_path, spur_distance = shortest_path(
                graph,
                spur_node,
                destination,
                banned_nodes,
                banned_edges
            )

            if spur_path is None:
                continue

            total_path = root_path[:-1] + spur_path
            path_key = tuple(total_path)

            if path_key in seen_paths:
                continue

            seen_paths.add(path_key)

            root_distance = path_distance(
                graph, root_path
            )

            total_distance = root_distance + spur_distance

            heapq.heappush(
                candidate_paths,
                (total_distance, path_key)
            )

        if not candidate_paths:
            break

        distance, path = heapq.heappop(candidate_paths)

        shortest_paths.append((list(path), distance))

    return shortest_paths


# Original UCS function (preserved)
def ucs(graph, start, destination):

    priority_queue = [(0, start)]

    visited = set()
    parent = {start: None}

    cost_so_far = {start: 0}
    explored = []

    while priority_queue:

        current_cost, current = heapq.heappop(priority_queue)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == destination:
            break

        for neighbour, distance in graph[current]:

            new_cost = current_cost + distance

            if neighbour not in cost_so_far or new_cost < cost_so_far[neighbour]:

                cost_so_far[neighbour] = new_cost
                parent[neighbour] = current

                heapq.heappush(
                    priority_queue,
                    (new_cost, neighbour)
                )

    if destination not in visited:
        return None, float("inf"), explored

    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()

    return path, cost_so_far[destination], explored
