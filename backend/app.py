
from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import math
from pathlib import Path

from graph import CampusGraph
from bfs import bfs
from ucs import ucs, k_shortest_paths
from gbfs import gbfs
from astar import astar


# =====================================
# 1. INITIALIZE FLASK APPLICATION
# =====================================

app = Flask(__name__)
CORS(app)


# =====================================
# 2. LOAD AND VALIDATE CAMPUS GRAPH
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

campus = CampusGraph()

campus.load_locations(BASE_DIR / "data" / "locations.json")
campus.load_paths(BASE_DIR / "data" / "campus_graph.json")

campus.check_graph()


# =====================================
# 3. HAVERSINE DISTANCE
# =====================================

def haversine(lat1, lon1, lat2, lon2):

    radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return radius * c


# =====================================
# 4. GENERATE HEURISTIC
# =====================================

def generate_heuristic(destination):

    heuristic = {}

    destination_data = campus.locations[destination]

    dest_lat = destination_data["latitude"]
    dest_lon = destination_data["longitude"]

    for location, data in campus.locations.items():

        lat = data["latitude"]
        lon = data["longitude"]

        if None in (lat, lon, dest_lat, dest_lon):

            heuristic[location] = 0

        else:

            heuristic[location] = haversine(
                lat, lon, dest_lat, dest_lon
            )

    return heuristic


# =====================================
# 5. CALCULATE PATH DISTANCE
# =====================================

def calculate_distance(graph, path):

    if not path:
        return None

    total = 0

    for i in range(len(path) - 1):

        current = path[i]
        next_location = path[i + 1]

        for neighbour, distance in graph[current]:

            if neighbour == next_location:
                total += distance
                break

    return total


# =====================================
# 6. CREATE TEMPORARY GRAPH
# =====================================

def create_working_graph(blocked_edges=None):

    working_graph = {
        location: connections.copy()
        for location, connections in campus.graph.items()
    }

    if blocked_edges is None:
        blocked_edges = []

    for edge in blocked_edges:

        if not isinstance(edge, list) or len(edge) != 2:
            raise ValueError(
                "Each blocked edge must contain two location names"
            )

        source, destination = edge

        if source not in working_graph or destination not in working_graph:
            raise ValueError(
                f"Invalid blocked connection: {source} - {destination}"
            )

        connected = any(
            neighbour == destination
            for neighbour, distance in working_graph[source]
        )

        if not connected:
            raise ValueError(
                f"Connection does not exist: {source} - {destination}"
            )

        working_graph[source] = [
            (neighbour, distance)
            for neighbour, distance in working_graph[source]
            if neighbour != destination
        ]

        working_graph[destination] = [
            (neighbour, distance)
            for neighbour, distance in working_graph[destination]
            if neighbour != source
        ]

    return working_graph


# =====================================
# 7. VALIDATE REQUEST
# =====================================

def validate_locations(data):

    if not isinstance(data, dict):
        return None, None, "Request must contain JSON data"

    start = data.get("start")
    destination = data.get("destination")

    if not isinstance(start, str) or not isinstance(destination, str):
        return None, None, "Start and destination must be valid location names"

    if start not in campus.graph:
        return None, None, f"Invalid starting location: {start}"

    if destination not in campus.graph:
        return None, None, f"Invalid destination: {destination}"

    return start, destination, None


# =====================================
# 8. RUN SELECTED ALGORITHM
# =====================================

def run_algorithm(algorithm, start, destination, graph):

    heuristic = generate_heuristic(destination)

    if algorithm == "BFS":

        path, explored = bfs(graph, start, destination)

        distance = calculate_distance(graph, path)

    elif algorithm == "UCS":

        path, distance, explored = ucs(
            graph, start, destination
        )

        if path is None:
            distance = None

    elif algorithm == "GBFS":

        path, explored = gbfs(
            graph, start, destination, heuristic
        )

        distance = calculate_distance(graph, path)

    elif algorithm == "A*":

        path, distance, explored = astar(
            graph, start, destination, heuristic
        )

        if path is None:
            distance = None

    else:

        raise ValueError("Unknown algorithm")

    return path, distance, explored


# =====================================
# 9. GET ROUTE COORDINATES
# =====================================

def get_coordinates(path):

    coordinates = []

    for location in path:

        data = campus.locations[location]

        coordinates.append([
            data["latitude"],
            data["longitude"]
        ])

    return coordinates


# =====================================
# 10. GENERATE ALTERNATIVE ROUTES
# =====================================

def generate_alternative_routes(graph, start, destination):

    routes = k_shortest_paths(
        graph,
        start,
        destination,
        k=5
    )

    alternative_routes = []

    for index, (path, distance) in enumerate(routes):

        alternative_routes.append({

            "rank": index + 1,

            "path": path,

            "distance": distance,

            "coordinates": get_coordinates(path),

            "is_shortest": index == 0

        })

    return alternative_routes


# =====================================
# 11. HOME ROUTE
# =====================================

@app.route("/")
def home():

    return "GIKI Navigator Backend is Running!"


# =====================================
# 12. FIND ROUTE API
# =====================================

@app.route("/api/route", methods=["POST"])
def find_route():

    data = request.get_json(silent=True)

    start, destination, error = validate_locations(data)

    if error:
        return jsonify({"error": error}), 400

    algorithm = data.get("algorithm")

    if algorithm not in ["BFS", "UCS", "GBFS", "A*"]:

        return jsonify({
            "error": "Choose BFS, UCS, GBFS, or A*."
        }), 400

    try:

        blocked_edges = data.get("blocked_edges", [])

        if not isinstance(blocked_edges, list):
            return jsonify({
                "error": "blocked_edges must be a list"
            }), 400

        working_graph = create_working_graph(blocked_edges)

    except ValueError as error:

        return jsonify({"error": str(error)}), 400

    start_time = time.perf_counter()

    path, distance, explored = run_algorithm(
        algorithm, start, destination, working_graph
    )

    execution_time = (
        time.perf_counter() - start_time
    ) * 1000

    if path is None:

        return jsonify({
            "error": "No route found",
            "explored": explored,
            "explored_count": len(explored)
        }), 404

    # Generate up to five alternative routes
    alternative_routes = generate_alternative_routes(
        working_graph,
        start,
        destination
    )

    return jsonify({

        "algorithm": algorithm,

        "start": start,
        "destination": destination,

        # Route selected by the chosen algorithm
        "path": path,
        "distance": distance,

        # All alternative routes, ranked by distance
        "alternative_routes": alternative_routes,

        "explored": explored,
        "explored_count": len(explored),

        "execution_time": execution_time,

        "coordinates": get_coordinates(path),

        "blocked_edges": blocked_edges

    })


# =====================================
# 13. COMPARE ALL ALGORITHMS API
# =====================================

@app.route("/api/compare", methods=["POST"])
def compare_algorithms():

    data = request.get_json(silent=True)

    start, destination, error = validate_locations(data)

    if error:
        return jsonify({"error": error}), 400

    blocked_edges = data.get("blocked_edges", [])

    if not isinstance(blocked_edges, list):
        return jsonify({
            "error": "blocked_edges must be a list"
        }), 400

    try:

        working_graph = create_working_graph(blocked_edges)

    except ValueError as error:

        return jsonify({"error": str(error)}), 400

    results = {}

    algorithms = ["BFS", "UCS", "GBFS", "A*"]

    for algorithm in algorithms:

        start_time = time.perf_counter()

        path, distance, explored = run_algorithm(
            algorithm,
            start,
            destination,
            working_graph
        )

        execution_time = (
            time.perf_counter() - start_time
        ) * 1000

        results[algorithm] = {

            "path": path,
            "distance": distance,

            "explored": explored,
            "explored_count": len(explored),

            "execution_time": execution_time

        }

    return jsonify({

        "start": start,
        "destination": destination,

        "blocked_edges": blocked_edges,

        "comparison": results

    })


# =====================================
# 14. RUN FLASK SERVER
# =====================================

if __name__ == "__main__":

    app.run(debug=True)
