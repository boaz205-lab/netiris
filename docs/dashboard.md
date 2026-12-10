---
title: Threat Dashboard
hide:
  - toc
---

# Africa Cyber Threat Dashboard

*Data is aggregated and updated every few hours. This is not a live feed.*

The dashboard below shows aggregated cyber threat events targeting or originating from the African region. It is designed to help students, researchers, and small business owners understand the digital threat landscape.

!!! note "Understanding this data"
    * **Source IP Location:** The map shows the geolocated origin of the traffic. Due to proxies, botnets, and compromised devices, this is **not** necessarily the physical location of the attacker.
    * **Coverage:** African data coverage may be thinner than other regions due to fewer local reporting sensors. A lack of data does not mean a lack of threats.
    * **Aggregation:** We never publish raw IP addresses, URLs, or file hashes. Counts below our minimum threshold are marked as "low count" to prevent identifying specific victims.

---

## Headline Numbers

<div id="summary-container" class="summary-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem;">
    <div class="md-typeset" style="padding: 1rem; background: var(--md-code-bg-color); border-radius: 4px;">
        <strong>Total Events (90d)</strong><br>
        <span id="stat-total" style="font-size: 1.5rem; font-weight: bold;">Loading...</span>
    </div>
    <div class="md-typeset" style="padding: 1rem; background: var(--md-code-bg-color); border-radius: 4px;">
        <strong>Top Category</strong><br>
        <span id="stat-top-cat" style="font-size: 1.5rem; font-weight: bold;">Loading...</span>
    </div>
    <div class="md-typeset" style="padding: 1rem; background: var(--md-code-bg-color); border-radius: 4px;">
        <strong>Last Updated</strong><br>
        <span id="stat-updated" style="font-size: 1rem;">Loading...</span>
    </div>
</div>

---

## Filters

<div class="dashboard-filters" style="display: flex; flex-wrap: wrap; gap: 1rem; margin-bottom: 2rem;">
    <div>
        <label for="filter-region" style="font-weight: bold; display: block; margin-bottom: 0.25rem;">Region</label>
        <select id="filter-region" aria-label="Filter by region">
            <option value="all">All Regions</option>
            <option value="Africa" selected>Africa</option>
            <option value="Europe">Europe</option>
            <option value="Asia">Asia</option>
            <option value="North America">North America</option>
            <option value="South America">South America</option>
            <option value="Oceania">Oceania</option>
        </select>
    </div>

    <div>
        <label for="filter-category" style="font-weight: bold; display: block; margin-bottom: 0.25rem;">Threat Category</label>
        <select id="filter-category" aria-label="Filter by threat category">
            <option value="all">All Categories</option>
            <option value="malware distribution">Malware Distribution</option>
            <option value="phishing">Phishing</option>
            <option value="exploited vulnerability">Exploited Vulnerabilities</option>
            <option value="botnet command server">Botnet C2</option>
            <option value="other">Other</option>
        </select>
    </div>

    <div>
        <label for="filter-time" style="font-weight: bold; display: block; margin-bottom: 0.25rem;">Time Range</label>
        <select id="filter-time" aria-label="Filter by time range">
            <option value="30d">Last 30 Days</option>
            <option value="90d" selected>Last 90 Days</option>
        </select>
    </div>
</div>

---

## Threat Map

<div id="map-container" style="height: 450px; width: 100%; border-radius: 8px; overflow: hidden; margin-bottom: 1rem;"></div>
<p style="font-size: 0.8rem; color: var(--md-default-fg-color--light);">
    <em>Map tiles: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>. Circles represent aggregated event counts by country.</em>
</p>

---

## Threat Distribution

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-top: 2rem;">
    <div>
        <h3>By Category</h3>
        <div style="height: 300px; position: relative;">
            <canvas id="chart-category"></canvas>
        </div>
    </div>
    <div>
        <h3>By Country (Top 10)</h3>
        <div style="height: 300px; position: relative;">
            <canvas id="chart-country"></canvas>
        </div>
    </div>
</div>

---

## Data Sources and Limitations

!!! warning "What this data cannot tell you"
    This dashboard aggregates data from public threat feeds. It does not represent the total volume of cybercrime in Africa. Many attacks, especially targeted mobile money fraud and local social engineering, are never reported to international feeds.

The data powering this dashboard is sourced from verified, public threat intelligence providers. For a full list of sources, their licenses, and how we process their data, please visit the [About & Sources page](../about/).

---

<script type="module">
    // Import our custom modules. 
    // Note: '../' is used because MkDocs builds this file into dashboard/index.html
    import { loadAllData } from '../assets/js/data.js';
    import { initFilters, getFilteredData } from '../assets/js/filters.js';
    import { drawMap } from '../assets/js/map.js';
    import { drawCharts } from '../assets/js/charts.js';

    // Helper to update the headline numbers
    function updateSummary(summary, filteredData) {
        if (summary) {
            document.getElementById('stat-total').textContent = summary.total_events ? summary.total_events.toLocaleString() : 'N/A';
            document.getElementById('stat-updated').textContent = new Date(summary.generated_at).toLocaleDateString();
        }
        // Calculate top category from filtered data
        if (filteredData && filteredData.length > 0) {
            const cats = {};
            filteredData.forEach(row => { cats[row.category] = (cats[row.category] || 0) + row.count; });
            const topCat = Object.keys(cats).reduce((a, b) => cats[a] > cats[b] ? a : b);
            document.getElementById('stat-top-cat').textContent = topCat || 'N/A';
        }
    }

    // 1. Initialize dropdown listeners
    initFilters();

    // 2. Load data and draw initial view
    const data = await loadAllData();
    
    if (data) {
        const filtered = getFilteredData(data.cube);
        updateSummary(data.summary, filtered);
        drawMap(filtered);
        drawCharts(filtered);
    } else {
        document.getElementById('summary-container').innerHTML = '<p>Failed to load dashboard data. Please check your connection or try again later.</p>';
    }

    // 3. Listen for filter changes and redraw
    window.addEventListener('netiris-filters-changed', () => {
        if (data) {
            const newFiltered = getFilteredData(data.cube);
            updateSummary(data.summary, newFiltered);
            drawMap(newFiltered);
            drawCharts(newFiltered);
        }
    });
</script>