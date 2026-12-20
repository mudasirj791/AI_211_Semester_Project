
import heapq

def astar(graph, start, destination, heuristic):

    priority_queue = [(heuristic[start], 0, start)]

    g_score = {start: 0}
    parent = {start: None}

    explored = []

    while priority_queue:
    
        f_cost, current_cost, current = heapq.heappop(priority_queue)

        # Ignore outdated queue entries
        if current_cost != g_score[current]:
            continue

        explored.append(current)

        if current == destination:
            break

        for neighbour, distance in graph[current]:

            new_cost = current_cost + distance

            if neighbour not in g_score or new_cost < g_score[neighbour]:

                g_score[neighbour] = new_cost
                parent[neighbour] = current

                f_cost = new_cost + heuristic[neighbour]

                heapq.heappush(
                    priority_queue,
                    (f_cost, new_cost, neighbour)
                )

    if destination not in g_score:
        return None, float("inf"), explored

    # Reconstruct path
    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()

    return path, g_score[destination], explored
