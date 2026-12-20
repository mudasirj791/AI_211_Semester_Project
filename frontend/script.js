
// =====================================
// 1. GLOBAL VARIABLES
// =====================================

let routeLayers = [];
let exploredChart = null;
let timeChart = null;

let locationMarkers = [];
let locationMarkerByName = {};

const routeColors = [
    "#16a34a",
    "#f59e0b",
    "#9333ea",
    "#e11d48"
];


// =====================================
// 2. INITIALIZE CAMPUS MAP
// =====================================

const map = L.map("map").setView([34.0687, 72.6449], 16);

L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    {
        attribution: "Tiles &copy; Esri",
        maxZoom: 19
    }
).addTo(map);

L.marker([34.0687, 72.6449])
    .addTo(map)
    .bindPopup("GIKI Campus Reference");


// =====================================
// 3. LOAD ALL CAMPUS LOCATIONS
// =====================================

async function loadCampusLocations() {

    try {

        const response = await fetch("../data/locations.json");

        if (!response.ok) {
            throw new Error("Could not load campus locations.");
        }

        const data = await response.json();

        locationMarkers.forEach(marker => map.removeLayer(marker));

        locationMarkers = [];
        locationMarkerByName = {};

        const mapPoints = [];

        for (const location of data.locations) {

            if (
                location.latitude === null ||
                location.longitude === null
            ) {
                continue;
            }

            const marker = L.marker([
                location.latitude,
                location.longitude
            ]).addTo(map);

            marker.bindPopup(`
                <strong>${escapeHTML(location.name)}</strong>
                <br>
                Status: ${escapeHTML(
                    location.coordinate_status || "Not specified"
                )}
            `);

            locationMarkers.push(marker);
            locationMarkerByName[location.name] = marker;

            mapPoints.push([
                location.latitude,
                location.longitude
            ]);
        }

        if (mapPoints.length > 0) {

            const bounds = L.latLngBounds(mapPoints);

            map.fitBounds(bounds, {
                padding: [30, 30]
            });

        }

    } catch (error) {

        console.error("Location loading error:", error);

    }
}

loadCampusLocations();


// =====================================
// 4. HELPER FUNCTIONS
// =====================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => {
        const replacements = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return replacements[character];
    });
}


function getBlockedEdges() {

    const selectedEdge =
        document.getElementById("blockedEdge").value;

    if (selectedEdge === "") {
        return [];
    }

    return [selectedEdge.split("|")];
}


function clearRouteLayers() {

    routeLayers.forEach(layer => map.removeLayer(layer));

    routeLayers = [];

    // Remove previous permanent labels
    Object.values(locationMarkerByName).forEach(marker => {
        marker.unbindTooltip();
    });

}


function getRouteBounds(allCoordinates) {

    const validPoints = allCoordinates.flat().filter(point =>
        point &&
        point.length === 2 &&
        point[0] !== null &&
        point[1] !== null
    );

    if (validPoints.length === 0) {
        return null;
    }

    return L.latLngBounds(validPoints);
}


// =====================================
// 5. DISPLAY ROUTE ALTERNATIVES
// =====================================

function displayAlternativeRoutes(alternatives) {

    let container = document.getElementById("alternative-routes");

    // Create route information section if it does not exist
    if (!container) {

        container = document.createElement("div");

        container.id = "alternative-routes";

        const mapElement = document.getElementById("map");

        mapElement.insertAdjacentElement("afterend", container);

    }

    if (!alternatives || alternatives.length === 0) {

        container.innerHTML = "<h3>No alternative routes available.</h3>";

        return;
    }

    let html = `
        <h3>Alternative Routes</h3>
        <p>The shortest route is highlighted in blue.</p>
        <div class="alternative-route-list">
    `;

    alternatives.forEach((route, index) => {

        const isShortest = index === 0;

        const color = isShortest
            ? "#2563eb"
            : routeColors[(index - 1) % routeColors.length];

        html += `
            <div style="
                border-left: 5px solid ${color};
                padding: 10px;
                margin: 10px 0;
                background: #f8fafc;
                border-radius: 5px;
            ">

                <strong>
                    ${isShortest ? "Shortest Route" : "Alternative Route " + route.rank}
                </strong>

                <p>
                    <strong>Distance:</strong>
                    ${route.distance} metres
                </p>

                <p>
                    <strong>Locations:</strong>
                    ${route.path.map(escapeHTML).join(" → ")}
                </p>

            </div>
        `;

    });

    html += "</div>";

    container.innerHTML = html;

}


// =====================================
// 6. DRAW ALTERNATIVE ROUTES ON MAP
// =====================================

function drawAlternativeRoutes(alternatives) {

    clearRouteLayers();

    if (!alternatives || alternatives.length === 0) {
        return;
    }

    const allCoordinates = [];

    // Draw alternative routes first
    alternatives.forEach((route, index) => {

        if (
            !route.coordinates ||
            route.coordinates.length === 0 ||
            !route.coordinates.every(coord =>
                Array.isArray(coord) &&
                coord.length === 2 &&
                coord[0] !== null &&
                coord[1] !== null
            )
        ) {
            return;
        }

        allCoordinates.push(route.coordinates);

        // First route is the shortest route
        if (index === 0) {
            return;
        }

        const color = routeColors[(index - 1) % routeColors.length];

        const line = L.polyline(route.coordinates, {
            color: color,
            weight: 4,
            opacity: 0.75,
            dashArray: "8, 8"
        }).addTo(map);

        line.bindPopup(`
            <strong>Alternative Route ${route.rank}</strong>
            <br>
            Distance: ${route.distance} metres
            <br>
            ${route.path.map(escapeHTML).join(" → ")}
        `);

        routeLayers.push(line);

    });


    // Get shortest route
    const shortestRoute = alternatives[0];

    if (
        shortestRoute.coordinates &&
        shortestRoute.coordinates.length > 0 &&
        shortestRoute.coordinates.every(coord =>
            Array.isArray(coord) &&
            coord.length === 2 &&
            coord[0] !== null &&
            coord[1] !== null
        )
    ) {

        // Draw shortest route in blue
        const shortestLine = L.polyline(
            shortestRoute.coordinates,
            {
                color: "#2563eb",
                weight: 7,
                opacity: 1
            }
        ).addTo(map);

        shortestLine.bindPopup(`
            <strong>Shortest Route</strong>
            <br>
            Distance: ${shortestRoute.distance} metres
            <br>
            ${shortestRoute.path.map(escapeHTML).join(" → ")}
        `);

        routeLayers.push(shortestLine);


        // Display location names directly at route coordinates
        shortestRoute.path.forEach((locationName, index) => {

            const coordinates = shortestRoute.coordinates[index];

            if (
                !coordinates ||
                coordinates[0] === null ||
                coordinates[1] === null
            ) {
                return;
            }

            const labelMarker = L.circleMarker(coordinates, {
                radius: 5,
                color: "#1d4ed8",
                weight: 2,
                fillColor: "#ffffff",
                fillOpacity: 1
            }).addTo(map);

            labelMarker.bindTooltip(
                escapeHTML(locationName),
                {
                    permanent: true,
                    direction: "top",
                    offset: [0, -8],
                    className: "route-location-label"
                }
            );

            routeLayers.push(labelMarker);

        });

    }


    // Fit map around all displayed routes
    const bounds = getRouteBounds(allCoordinates);

    if (bounds) {

        map.fitBounds(bounds, {
            padding: [50, 50]
        });

    }

}


// =====================================
// 7. FIND ROUTE FUNCTION
// =====================================

async function findRoute() {

    const start = document.getElementById("start").value;
    const destination = document.getElementById("destination").value;
    const algorithm = document.getElementById("algorithm").value;

    const blockedEdges = getBlockedEdges();

    if (start === destination) {

        alert("Starting location and destination must be different.");

        return;
    }

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/route",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    start: start,
                    destination: destination,
                    algorithm: algorithm,
                    blocked_edges: blockedEdges
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {

            alert(data.error || "Could not calculate route.");

            return;
        }

        if (!data.path) {

            alert("No route found between these locations.");

            clearRouteLayers();

            return;
        }


        // Display selected algorithm's result

        document.getElementById("path").innerText =
            "Path (" + algorithm + "): " + data.path.join(" → ");

        document.getElementById("distance").innerText =
            "Distance: " + data.distance + " metres";

        document.getElementById("explored").innerText =
            "Explored Locations: " + data.explored.join(", ");

        document.getElementById("time").innerText =
            "Execution Time: " + data.execution_time.toFixed(4) + " ms";


        // Display blocked path information

        if (blockedEdges.length > 0) {

            document.getElementById("time").innerText +=
                "\nBlocked Path: " + blockedEdges[0].join(" - ");

        }


        // Display and draw alternative routes

        if (
            data.alternative_routes &&
            data.alternative_routes.length > 0
        ) {

            displayAlternativeRoutes(data.alternative_routes);

            drawAlternativeRoutes(data.alternative_routes);

        } else {

            // Fallback for older backend response
            clearRouteLayers();

            if (
                data.coordinates &&
                data.coordinates.length > 0 &&
                data.coordinates.every(coord =>
                    coord[0] !== null && coord[1] !== null
                )
            ) {

                const line = L.polyline(data.coordinates, {
                    color: "#2563eb",
                    weight: 7
                }).addTo(map);

                routeLayers.push(line);

                map.fitBounds(line.getBounds(), {
                    padding: [40, 40]
                });

            }

            displayAlternativeRoutes([]);

        }

    } catch (error) {

        alert("Could not connect to the backend. Make sure Flask is running.");

        console.error(error);

    }

}


// =====================================
// 8. COMPARE ALL ALGORITHMS FUNCTION
// =====================================

async function compareAlgorithms() {

    const start = document.getElementById("start").value;
    const destination = document.getElementById("destination").value;

    const blockedEdges = getBlockedEdges();

    const resultsContainer =
        document.getElementById("comparison-results");

    if (start === destination) {

        alert("Starting location and destination must be different.");

        return;
    }

    resultsContainer.innerHTML = "<p>Comparing algorithms...</p>";

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/compare",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    start: start,
                    destination: destination,
                    blocked_edges: blockedEdges
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {

            resultsContainer.innerText =
                data.error || "Comparison failed.";

            return;
        }

        const comparison = data.comparison;

        const algorithms = [];
        const exploredCounts = [];
        const executionTimes = [];


        // Comparison heading

        let tableHTML = `
            <p>
                <strong>Starting Location:</strong> ${escapeHTML(start)}
            </p>

            <p>
                <strong>Destination:</strong> ${escapeHTML(destination)}
            </p>
        `;

        if (blockedEdges.length > 0) {

            tableHTML += `
                <p>
                    <strong>Blocked Path:</strong>
                    ${escapeHTML(blockedEdges[0][0])} -
                    ${escapeHTML(blockedEdges[0][1])}
                </p>
            `;

        } else {

            tableHTML += `
                <p>
                    <strong>Blocked Path:</strong> None
                </p>
            `;

        }


        // Comparison table

        tableHTML += `
            <table>
                <thead>
                    <tr>
                        <th>Algorithm</th>
                        <th>Path</th>
                        <th>Distance (m)</th>
                        <th>Explored Nodes</th>
                        <th>Execution Time (ms)</th>
                    </tr>
                </thead>

                <tbody>
        `;

        for (const [algorithm, result] of Object.entries(comparison)) {

            const path = result.path
                ? result.path.map(escapeHTML).join(" → ")
                : "No route found";

            const distance = result.distance ?? "--";

            const exploredCount = result.explored_count ?? "--";

            const executionTime =
                typeof result.execution_time === "number"
                    ? result.execution_time.toFixed(4)
                    : "--";

            algorithms.push(algorithm);

            exploredCounts.push(result.explored_count ?? 0);

            executionTimes.push(result.execution_time ?? 0);

            tableHTML += `
                <tr>
                    <td><strong>${escapeHTML(algorithm)}</strong></td>
                    <td>${path}</td>
                    <td>${distance}</td>
                    <td>${exploredCount}</td>
                    <td>${executionTime}</td>
                </tr>
            `;

        }

        tableHTML += `
                </tbody>
            </table>
        `;

        resultsContainer.innerHTML = tableHTML;


        // Update comparison charts

        createExploredChart(algorithms, exploredCounts);

        createTimeChart(algorithms, executionTimes);

    } catch (error) {

        resultsContainer.innerText =
            "Could not connect to the backend. Make sure Flask is running.";

        console.error(error);

    }

}


// =====================================
// 9. EXPLORED NODES COMPARISON CHART
// =====================================

function createExploredChart(algorithms, exploredCounts) {

    const ctx = document.getElementById("exploredChart");

    if (exploredChart !== null) {
        exploredChart.destroy();
    }

    exploredChart = new Chart(ctx, {

        type: "bar",

        data: {

            labels: algorithms,

            datasets: [{

                label: "Explored Nodes",

                data: exploredCounts,

                backgroundColor: [
                    "#2563eb",
                    "#16a34a",
                    "#f59e0b",
                    "#9333ea"
                ],

                borderWidth: 1

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                title: {
                    display: true,
                    text: "Number of Explored Nodes"
                },

                legend: {
                    display: false
                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    },

                    title: {
                        display: true,
                        text: "Number of Nodes"
                    }

                },

                x: {

                    title: {
                        display: true,
                        text: "Search Algorithms"
                    }

                }

            }

        }

    });

}


// =====================================
// 10. EXECUTION TIME COMPARISON CHART
// =====================================

function createTimeChart(algorithms, executionTimes) {

    const ctx = document.getElementById("timeChart");

    if (timeChart !== null) {
        timeChart.destroy();
    }

    timeChart = new Chart(ctx, {

        type: "bar",

        data: {

            labels: algorithms,

            datasets: [{

                label: "Execution Time (ms)",

                data: executionTimes,

                backgroundColor: [
                    "#2563eb",
                    "#16a34a",
                    "#f59e0b",
                    "#9333ea"
                ],

                borderWidth: 1

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                title: {
                    display: true,
                    text: "Execution Time of Search Algorithms"
                },

                legend: {
                    display: false
                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "Execution Time (ms)"
                    }

                },

                x: {

                    title: {
                        display: true,
                        text: "Search Algorithms"
                    }

                }

            }

        }

    });

}
