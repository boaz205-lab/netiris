import { currentFilters } from './filters.js';

// Initialize Leaflet map
const map = L.map('map-container').setView([0, 20], 2); // Centered roughly on Africa

// Add the base tile layer (OpenStreetMap)
const tileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

// Function to draw data on the map
export function drawMap(filteredData) {
    // 1. Clear existing markers/layers (except the base tile layer)
    map.eachLayer((layer) => {
        if (layer !== tileLayer) {
            map.removeLayer(layer);
        }
    });

    if (!filteredData || filteredData.length === 0) return;

    // 2. Group data by country to get totals for the map
    // (Assuming your cube has 'country', 'count', and you have a way to get lat/lng)
    // TODO: You will need to join this with your african_countries.csv data to get coordinates.
    
    filteredData.forEach(row => {
        // Example: Adding a simple circle marker for each row
        // In a real implementation, you would aggregate by country first.
        if (row.lat && row.lng) {
            L.circleMarker([row.lat, row.lng], {
                radius: 8,
                fillColor: "#85573A", // TODO: Use your NetIris accent color
                color: "#fff",
                weight: 1,
                opacity: 1,
                fillOpacity: 0.8
            }).addTo(map).bindPopup(`<b>${row.country}</b><br>Count: ${row.count}`);
        }
    });
}