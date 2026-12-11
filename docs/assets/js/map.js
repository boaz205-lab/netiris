import { COUNTRY_CENTROIDS, MIN_COUNT_TO_SHOW } from './config.js';

const map = L.map('map-container', {
    center: [20, 0],
    zoom: 2,
    minZoom: 2,
    maxZoom: 7,
    zoomControl: true
});

const lightTiles = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
});

const darkTiles = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
    subdomains: 'abcd',
    maxZoom: 19
});

let currentTileLayer = lightTiles.addTo(map);

const htmlElement = document.documentElement;
const themeObserver = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        if (mutation.attributeName === 'data-md-color-scheme') {
            const isDark = htmlElement.getAttribute('data-md-color-scheme') === 'slate';
            map.removeLayer(currentTileLayer);
            currentTileLayer = isDark ? darkTiles : lightTiles;
            currentTileLayer.addTo(map);
        }
    });
});
themeObserver.observe(htmlElement, { attributes: true });

export function drawMap(filteredData, minCount = MIN_COUNT_TO_SHOW) {
    map.eachLayer((layer) => {
        if (layer !== currentTileLayer) {
            map.removeLayer(layer);
        }
    });

    const emptyState = document.getElementById('map-empty-state');
    if (!filteredData || filteredData.length === 0) {
        if (emptyState) emptyState.hidden = false;
        return;
    }

    const countryTotals = {};
    filteredData.forEach(row => {
        if (row.low_count || !Number.isFinite(row.count) || row.count < minCount) return;

        if (!countryTotals[row.country]) {
            countryTotals[row.country] = 0;
        }
        countryTotals[row.country] += row.count;
    });

    Object.keys(countryTotals).forEach(countryCode => {
        const coords = COUNTRY_CENTROIDS[countryCode];
        const count = countryTotals[countryCode];

        if (coords) {
            const radius = Math.min(Math.max(count / 5, 5), 25);
            const isLowCount = count < minCount;
            const fillColor = isLowCount ? '#C8996B' : '#85573A';

            L.circleMarker([coords.lat, coords.lng], {
                radius: radius,
                fillColor: fillColor,
                color: "#fff",
                weight: 1,
                opacity: 1,
                fillOpacity: 0.7
            })
            .addTo(map)
            .bindPopup(`
                <b>${coords.name} (${countryCode})</b><br>
                Events: ${count} ${isLowCount ? '<br><i>(Low count)</i>' : ''}
            `);
        }
    });

    if (emptyState) {
        emptyState.hidden = Object.keys(countryTotals).some(countryCode => COUNTRY_CENTROIDS[countryCode]);
    }
}
