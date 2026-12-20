
import heapq

def astar(graph, start, destination, heuristic):

    priority_queue = [(heuristic[start], 0, start)]

    g_score = {start: 0}
    parent = {start: None}

    explored = []

 