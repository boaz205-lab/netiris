---
title: Threat Dashboard
---

# Africa Cyber Threat Dashboard

*Data is aggregated and updated every few hours. [Read about our data sources](/about).*

## Filters

<div class="dashboard-filters" style="display: flex; gap: 1rem; margin-bottom: 2rem;">
    <select id="filter-region">
        <option value="all">All Regions</option>
        <option value="Africa" selected>Africa</option>
        <option value="Europe">Europe</option>
        <option value="Asia">Asia</option>
        <!-- Add other continents -->
    </select>

    <select id="filter-category">
        <option value="all">All Categories</option>
        <option value="malware distribution">Malware</option>
        <option value="phishing">Phishing</option>
        <option value="exploited vulnerability">Exploited Vulnerabilities</option>
    </select>

    <select id="filter-time">
        <option value="30d">Last 30 Days</option>
        <option value="90d" selected>Last 90 Days</option>
    </select>
</div>

## Map and Charts

<div id="map-container" style="height: 400px; width: 100%;"></div>
<div id="chart-container" style="height: 300px; width: 100%;"></div>

<script type="module">
    import { initFilters } from '../assets/js/filters.js';
    import { loadData } from '../assets/js/data.js';
    import { drawMap } from '../assets/js/map.js';
    import { drawCharts } from '../assets/js/charts.js';

    // Initialize everything when the page loads
    document.addEventListener('DOMContentLoaded', async () => {
        initFilters();
        const data = await loadData(); // Fetches cube.json
        
        // Draw initial view
        drawMap(data);
        drawCharts(data);

        // Redraw when filters change
        window.addEventListener('filtersChanged', () => {
            const filtered = window.getFilteredData(data.cube); // You'll need to expose this
            drawMap(filtered);
            drawCharts(filtered);
        });
    });
</script>