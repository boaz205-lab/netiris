import { MIN_COUNT_TO_SHOW } from './config.js'; // Assuming you export this from a config file, or hardcode it as 5

// 1. Map Configuration & Centroids
// A subset of African country centroids. Expand this list using your config/african_countries.csv data!
const AFRICA_CENTROIDS = {
    'KE': { lat: -0.0236, lng: 37.9062, name: 'Kenya' },
    'NG': { lat: 9.0820, lng: 8.6753, name: 'Nigeria' },
    'ZA': { lat: -30.5595, lng: 22.9375, name: 'South Africa' },
    'EG': { lat: 26.8206, lng: 30.8025, name: 'Egypt' },
    'GH': { lat: 7.9465, lng: -1.0232, name: 'Ghana' },
    'TZ': { lat: -6.3690, lng: 34.8888, name: 'Tanzania' },
    'UG': { lat: 1.3733, lng: 32.2903, name: 'Uganda' },
    'ET': { lat: 9.1450, lng: 40.4897, name: 'Ethiopia' },
    'DZ': { lat: 28.0339, lng: 1.6596, name: 'Algeria' },
    'MA': { lat: 31.7917, lng: -7.0926, name: 'Morocco' },
    'AO': { lat: -11.2027, lng: 17.8739, name: 'Angola' },
    'BJ': { lat: 9.3077, lng: 2.3158, name: 'Benin' },
    'BW': { lat: -22.3285, lng: 24.6849, name: 'Botswana' },
    'BF': { lat: 12.2383, lng: -1.5616, name: 'Burkina Faso' },
    'BI': { lat: -3.3731, lng: 29.9189, name: 'Burundi' },
    'CV': { lat: 16.5388, lng: -23.0418, name: 'Cabo Verde' },
    'CM': { lat: 7.3697, lng: 12.3547, name: 'Cameroon' },
    'CF': { lat: 6.6111, lng: 20.9394, name: 'Central African Republic' },
    'TD': { lat: 15.4542, lng: 18.7322, name: 'Chad' },
    'KM': { lat: -11.6455, lng: 43.3333, name: 'Comoros' },
    'CG': { lat: -0.2280, lng: 15.8277, name: 'Republic of the Congo' },
    'CD': { lat: -4.0383, lng: 21.7587, name: 'Democratic Republic of the Congo' },
    'CI': { lat: 7.5400, lng: -5.5471, name: "Cote d'Ivoire" },
    'DJ': { lat: 11.8251, lng: 42.5903, name: 'Djibouti' },
    'GQ': { lat: 1.6508, lng: 10.2679, name: 'Equatorial Guinea' },
    'ER': { lat: 15.1794, lng: 39.7823, name: 'Eritrea' },
    'SZ': { lat: -26.5225, lng: 31.4659, name: 'Eswatini' },
    'GA': { lat: -0.8037, lng: 11.6094, name: 'Gabon' },
    'GM': { lat: 13.4432, lng: -15.3101, name: 'Gambia' },
    'GN': { lat: 9.9456, lng: -9.6966, name: 'Guinea' },
    'GW': { lat: 11.8037, lng: -15.1804, name: 'Guinea-Bissau' },
    'LS': { lat: -29.6099, lng: 28.2336, name: 'Lesotho' },
    'LR': { lat: 6.4281, lng: -9.4295, name: 'Liberia' },
    'LY': { lat: 26.3351, lng: 17.2283, name: 'Libya' },
    'MG': { lat: -18.7669, lng: 46.8691, name: 'Madagascar' },
    'MW': { lat: -13.2543, lng: 34.3015, name: 'Malawi' },
    'ML': { lat: 17.5707, lng: -3.9962, name: 'Mali' },
    'MR': { lat: 21.0079, lng: -10.9408, name: 'Mauritania' },
    'MU': { lat: -20.3484, lng: 57.5522, name: 'Mauritius' },
    'MZ': { lat: -18.6657, lng: 35.5296, name: 'Mozambique' },
    'NA': { lat: -22.9576, lng: 18.4904, name: 'Namibia' },
    'NE': { lat: 17.6078, lng: 8.0817, name: 'Niger' },
    'RW': { lat: -1.9403, lng: 29.8739, name: 'Rwanda' },
    'ST': { lat: 0.1864, lng: 6.6131, name: 'Sao Tome and Principe' },
    'SN': { lat: 14.4974, lng: -14.4524, name: 'Senegal' },
    'SC': { lat: -4.6796, lng: 55.4920, name: 'Seychelles' },
    'SL': { lat: 8.4606, lng: -11.7799, name: 'Sierra Leone' },
    'SO': { lat: 5.1521, lng: 46.1996, name: 'Somalia' },
    'SS': { lat: 6.8770, lng: 31.3070, name: 'South Sudan' },
    'SD': { lat: 12.8628, lng: 30.2176, name: 'Sudan' },
    'TG': { lat: 8.6195, lng: 0.8248, name: 'Togo' },
    'TN': { lat: 33.8869, lng: 9.5375, name: 'Tunisia' },
    'ZM': { lat: -13.1339, lng: 27.8493, name: 'Zambia' },
    'ZW': { lat: -19.0154, lng: 29.1549, name: 'Zimbabwe' }
};

// 2. Initialize Leaflet Map
// Centered on Africa, zoom level 3 shows the whole continent well on mobile and desktop
const map = L.map('map-container', {
    center: [2, 20], 
    zoom: 3,
    minZoom: 2,
    maxZoom: 7,
    zoomControl: true
});

// 3. Tile Layers (Light and Dark mode)
const lightTiles = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
});

const darkTiles = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
    subdomains: 'abcd',
    maxZoom: 19
});

// Add default (light) tiles
let currentTileLayer = lightTiles.addTo(map);

// 4. Theme Observer (Swaps tiles when MkDocs toggles dark mode)
const htmlElement = document.documentElement;
const themeObserver = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        if (mutation.attributeName === 'data-md-color-scheme') {
            const isDark = htmlElement.getAttribute('data-md-color-scheme') === 'slate';
            
            // Remove old layer, add new one
            map.removeLayer(currentTileLayer);
            currentTileLayer = isDark ? darkTiles : lightTiles;
            currentTileLayer.addTo(map);
        }
    });
});
themeObserver.observe(htmlElement, { attributes: true });

// 5. Main Draw Function
export function drawMap(filteredData) {
    // Clear existing markers (keep the base tile layer)
    map.eachLayer((layer) => {
        if (layer !== currentTileLayer) {
            map.removeLayer(layer);
        }
    });

    if (!filteredData || filteredData.length === 0) return;

    // Aggregate data by country code
    const countryTotals = {};
    filteredData.forEach(row => {
        if (!countryTotals[row.country]) {
            countryTotals[row.country] = 0;
        }
        countryTotals[row.country] += row.count;
    });

    // Draw circle markers
    Object.keys(countryTotals).forEach(countryCode => {
        const coords = AFRICA_CENTROIDS[countryCode];
        const count = countryTotals[countryCode];

        if (coords) {
            // Scale radius: minimum 5px, maximum 25px based on count
            const radius = Math.min(Math.max(count / 5, 5), 25);
            
            // Check if it's a "low count" based on your Variables Reference
            const isLowCount = count < MIN_COUNT_TO_SHOW;
            const fillColor = isLowCount ? '#C8996B' : '#85573A'; // Lighter accent for low counts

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
                Events: ${count} ${isLowCount ? '<br><i>(Low count - may not indicate a trend)</i>' : ''}
            `);
        }
    });
}