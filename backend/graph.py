
import json


class CampusGraph:

    def __init__(self):

        # Adjacency list
        self.graph = {}

        # Store coordinates of locations
        self.locations = {}

        # Store graph validation warnings
        self.warnings = []

    # Add a location (vertex)
    def add_location(self, name, latitude=None, longitude=None):

        if name not in self.graph:
            self.graph[name] = []

        self.locations[name] = {
            "latitude": latitude,
            "longitude": longitude
        }

    # Add a walking path (weighted edge)
    def add_path(self, source, destination, distance):

        if source == destination:
            raise ValueError("A location cannot connect to itself")

        if not isinstance(distance, (int, float)) or isinstance(distance, bool) or distance <= 0:
            raise ValueError("Distance must be a positive number")

        if source not in self.graph:
            self.add_location(source)

        if destination not in self.graph:
            self.add_location(destination)

        # Prevent duplicate connections
        if any(neighbour == destination for neighbour, _ in self.graph[source]):
            self.warnings.append(
                f"Duplicate connection: {source} - {destination}"
            )
            return

        # Undirected graph
        self.graph[source].append((destination, distance))
        self.graph[destination].append((source, distance))

    # Display the graph
    def display_graph(self):

        for location in self.graph:
            print(location, ":", self.graph[location])

    # Load locations
    def load_locations(self, file_path):

        with open(file_path, "r") as file:
            data = json.load(file)

        for location in data["locations"]:

            name = location["name"]
            latitude = location["latitude"]
            longitude = location["longitude"]

            self.add_location(name, latitude, longitude)

    # Load paths
    def load_paths(self, file_path):

        with open(file_path, "r") as file:
            data = json.load(file)

        for edge in data["edges"]:

            source = edge["source"]
            destination = edge["destination"]
            distance = edge["distance"]

            # Check that both locations exist in locations.json
            if source not in self.locations:
                raise ValueError(
                    f"Location missing from locations.json: {source}"
                )

            if destination not in self.locations:
                raise ValueError(
                    f"Location missing from locations.json: {destination}"
                )

            self.add_path(source, destination, distance)

    # Validate the complete graph
    def validate_graph(self):

        errors = []

        for location, connections in self.graph.items():

            for neighbour, distance in connections:

                if neighbour not in self.graph:
                    errors.append(
                        f"Missing vertex: {neighbour}"
                    )

                if distance <= 0:
                    errors.append(
                        f"Invalid distance: {location} - {neighbour}"
                    )

        return errors

    # Display validation results
    def check_graph(self):

        errors = self.validate_graph()

        if errors:
            print("Graph validation failed:")

            for error in errors:
                print("-", error)

        else:
            print("Graph validation successful!")

        for warning in self.warnings:
            print("Warning:", warning)
