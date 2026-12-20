
import heapq

def gbfs(graph, start, destination, heuristic):

    priority_queue = [(heuristic[start], start)]

    visited = set()
    discovered = {start}

    parent = {start: None}
    explored = []
