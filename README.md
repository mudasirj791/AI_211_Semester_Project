# GIKI Navigator – AI-Based Campus Navigation System

An AI-based campus navigation system that finds routes between different locations at Ghulam Ishaq Khan Institute of Engineering Sciences and Technology (GIKI) using Artificial Intelligence search algorithms.

The system represents the GIKI campus as a weighted graph, where locations are nodes and paths between locations are edges. Users can select their starting point, destination, and search algorithm to find a suitable route across the campus.

---

## Project Overview

Navigating a large university campus can sometimes be challenging, especially for new students and visitors. GIKI Navigator addresses this problem by providing an interactive campus navigation system powered by AI search algorithms.

The project uses graph-based search techniques to calculate routes between different campus locations. It also allows users to compare multiple search algorithms based on their performance, explored locations, execution time, and route distance.

## Features

- **Interactive Campus Map:** Displays important locations across the GIKI campus.
- **Route Finding:** Finds a route between a selected starting location and destination.
- **Multiple AI Search Algorithms:** Supports BFS, UCS, GBFS, and A* search.
- **Algorithm Comparison:** Allows users to compare different algorithms.
- **Route Visualization:** Displays the calculated route on the campus map.
- **Blocked Paths:** Supports alternative route finding when paths are blocked.
- **Performance Analysis:** Displays route distance, explored locations, and execution time.
- **Multiple Shortest Routes:** Includes Yen's K-Shortest Paths algorithm for finding alternative routes.

## AI Search Algorithms

The project implements the following Artificial Intelligence search algorithms:

### 1. Breadth-First Search (BFS)

BFS explores the graph level by level, visiting neighboring locations before moving to locations further away.

- Uses a queue data structure.
- Finds a path with the minimum number of edges.
- Does not consider edge weights when selecting a route.

### 2. Uniform Cost Search (UCS)

UCS expands the location with the lowest accumulated path cost.

- Uses a priority queue.
- Considers the distance between locations.
- Finds an optimal minimum-cost route when edge costs are nonnegative.

### 3. Greedy Best-First Search (GBFS)

GBFS selects the next location based on its estimated distance from the destination.

- Uses a heuristic function.
- Prioritizes locations that appear closer to the destination.
- Can find routes quickly but does not guarantee an optimal solution.

### 4. A* Search

A* combines the actual cost of reaching a location with the estimated cost of reaching the destination.

It uses the evaluation function:

**f(n) = g(n) + h(n)**

Where:

- `g(n)` = Actual cost from the starting location to the current location.
- `h(n)` = Estimated cost from the current location to the destination.
- `f(n)` = Estimated total cost of the route through the current location.

A* can find an optimal route when the heuristic satisfies the required conditions, such as admissibility, and the algorithm handles explored states correctly.

### 5. Yen's K-Shortest Paths Algorithm

The project also includes Yen's algorithm to generate multiple alternative shortest loop-free paths between two locations.

This is useful when the shortest route is unavailable or blocked.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend logic and AI algorithms |
| Flask | Backend API framework |
| Flask-CORS | Cross-Origin Resource Sharing |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend functionality |
| Leaflet.js | Interactive campus map |
| Chart.js | Algorithm comparison charts |
| JSON | Campus locations and graph data |

## Project Structure

```text
AI_211_Semester_Project/
│
├── backend/
│   ├── app.py
│   ├── astar.py
│   ├── bfs.py
│   ├── gbfs.py
│   ├── graph.py
│   └── ucs.py
│
├── data/
│   ├── campus_graph.json
│   └── locations.json
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
└── README.md
```

## Dataset Description

The project uses two JSON files to represent the GIKI campus.

### 1. campus_graph.json

This file contains the graph representation of the campus.

- Locations are represented as graph vertices (nodes).
- Connections between locations are represented as edges.
- Each edge contains an estimated distance.
- The graph is weighted and undirected.

### 2. locations.json

This file contains the geographical coordinates of campus locations.

- Location names.
- Latitude values.
- Longitude values.

These coordinates are used to display location markers on the interactive campus map.

## Campus Locations

The system includes important GIKI locations, such as:

- Main Gate
- Library
- Academic Block
- Administration Block
- Auditorium
- Medical Center
- Sports Complex
- Guest House
- Faculty Club
- Campus Market
- GIKafe
- Central Mess
- FCSE
- FME
- FBS
- Student Mosque

## How the System Works

The overall working process is as follows:

1. The user opens the GIKI Navigator interface.
2. The user selects a starting location.
3. The user selects a destination.
4. The user chooses an AI search algorithm.
5. The user can optionally select a blocked path.
6. The frontend sends the selected information to the backend.
7. The backend processes the request using the selected search algorithm.
8. The algorithm searches the campus graph and calculates a route.
9. The backend returns the route information.
10. The frontend displays the route on the interactive map along with performance information.

## Installation and Setup

### Prerequisites

Make sure the following software is installed:

- Python 3.9 or later
- Visual Studio Code (recommended)
- A modern web browser

### Step 1: Clone the Repository

```bash
git clone https://github.com/mudasirj791/AI_211_Semester_Project.git
```

### Step 2: Navigate to the Project Directory

```bash
cd AI_211_Semester_Project
```

### Step 3: Install Backend Dependencies

```bash
py -m pip install Flask flask-cors
```

### Step 4: Run the Backend

Navigate to the backend directory:

```bash
cd backend
```

Run the application:

```bash
py app.py
```

The Flask backend is expected to run locally on:

```text
http://127.0.0.1:5000
```

### Step 5: Open the Frontend

Open the `frontend/index.html` file in your web browser.

For a better development experience, you can use the Live Server extension in Visual Studio Code.

---

## Backend API Communication

The frontend JavaScript is designed to communicate with the Flask backend through HTTP requests.

The expected API endpoints are:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/route` | POST | Finds a route using the selected algorithm |
| `/api/compare` | POST | Compares the performance of search algorithms |

The route request includes information such as:

- Starting location
- Destination
- Selected algorithm
- Blocked paths

The backend is expected to return information such as:

- Calculated route
- Total distance
- Explored locations
- Execution time

**Note:** The current backend code must implement these Flask API routes for complete frontend-backend integration. The frontend requests these endpoints, but the existing `app.py` currently contains an A* function rather than a complete Flask API application.

## Performance Evaluation

The project evaluates the search algorithms using the following parameters:

1. **Path Distance:** Total estimated distance of the calculated route.
2. **Explored Locations:** Number of locations explored during the search.
3. **Execution Time:** Time taken by the algorithm to find the route.
4. **Route Quality:** Whether the algorithm finds an optimal or non-optimal route.

These parameters help demonstrate the differences between uninformed and informed search algorithms.

## Future Improvements

- Improve the accuracy of campus path distances.
- Implement a fully integrated Flask backend API.
- Improve heuristic calculations using geographical coordinates.
- Add real-time path availability.
- Improve route recommendations for blocked paths.
- Add more campus locations and walking paths.

## Project Information

**Project Name:** GIKI Navigator – AI-Based Campus Navigation System

**Course:** AI211 – Introduction to Artificial Intelligence

**Institution:** Ghulam Ishaq Khan Institute of Engineering Sciences and Technology (GIKI)

**Project Type:** AI-Based Graph Search and Campus Navigation System

**Repository:** https://github.com/mudasirj791/AI_211_Semester_Project.git

---

*GIKI Navigator demonstrates the practical application of Artificial Intelligence search algorithms in solving a real-world campus navigation problem.*