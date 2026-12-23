---
title: Threat Dashboard
hide:
  - toc
---

# Cyber Threat Dashboard

*Data is aggregated and updated every few hours. This is not a live feed.*

The dashboard summarizes aggregated events from public cyber threat feeds. Use the region filter to focus on Africa or another region. Some sources report global events without a country location; these remain labeled as global rather than being assigned to a specific country.

!!! note "Understanding this data"
    * **Source IP Location:** The map groups geolocated IP events at country centroids; it does not show precise IP locations. Due to proxies, botnets, and compromised devices, this is **not** necessarily the physical location of the attacker. Global records without country-level location are not shown on the map.
    * **Coverage:** African data coverage may be thinner than other regions due to fewer local reporting sensors. A lack of data does not mean a lack of threats.
    * **Aggregation:** We never publish raw IP addresses, URLs, or file hashes. Exact counts below the minimum threshold are withheld from the public data and omitted from charts and map markers.

---

## Headline Numbers

<div id="summary-container" class="summary-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem;">
    <div class="md-typeset" style="padding: 1rem; background: var(--md-code-bg-color); border-radius: 4px;">
        <strong>Events in selection</strong><br>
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
<p id="charts-empty-state" role="status" hidden>No chart values meet the public count threshold for this selection.</p>

---

## Filters

<div class="dashboard-filters" style="display: flex; flex-wrap: wrap; gap: 1rem; margin-bottom: 2rem;">
    <div>
        <label for="filter-region" style="font-weight: bold; display: block; margin-bottom: 0.25rem;">Region</label>
        <select id="filter-region" aria-label="Filter by region">
            <option value="all" selected>All Regions</option>
            <option value="Africa">Africa</option>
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
<p id="map-empty-state" role="status" hidden>No country-level locations meet the public count threshold for this selection.</p>
<p style="font-size: 0.8rem; color: var(--md-default-fg-color--light);">
    <em>Map tiles: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>. Circles represent aggregated event counts at country centroids.</em>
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

## 📊 Visual Analytics

### Daily Threat Trends

![Daily Threat Events](data/public/charts/time_series.png)

### Top Affected Countries

![Top Countries](data/public/charts/top_countries.png)

### Threat Categories

![Categories](data/public/charts/category_distribution.png)

### Data Sources Comparison

![Sources](data/public/charts/source_comparison.png)

### Country vs Category Heatmap

![Heatmap](data/public/charts/country_category_heatmap.png)

### Weekly Activity

![Weekly](data/public/charts/weekly_trend.png)

---

## Data Sources and Limitations

!!! warning "What this data cannot tell you"
    This dashboard aggregates data from public threat feeds. It does not represent the total volume of cybercrime in Africa. Many attacks, especially targeted mobile money fraud and local social engineering, are never reported to international feeds.

The data powering this dashboard is sourced from public threat intelligence providers. For source details, licenses, and processing notes, visit the [About & Sources page](about.md).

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
            document.getElementById('stat-updated').textContent = new Date(summary.generated_at).toLocaleDateString();
        }
        // Calculate top category from filtered data
        const publishableData = (filteredData || []).filter(row =>
            !row.low_count && Number.isFinite(row.count)
        );
        const visibleTotal = publishableData.reduce((total, row) => total + row.count, 0);
        const hasSuppressedCounts = (filteredData || []).some(row => row.low_count);
        let totalLabel = visibleTotal.toLocaleString();
        if (hasSuppressedCounts) {
            totalLabel = visibleTotal > 0 ? `At least ${totalLabel}` : 'Below threshold';
        }
        document.getElementById('stat-total').textContent = totalLabel;

        if (publishableData.length > 0) {
            const cats = {};
            publishableData.forEach(row => { cats[row.category] = (cats[row.category] || 0) + row.count; });
            const topCat = Object.keys(cats).reduce((a, b) => cats[a] > cats[b] ? a : b);
            document.getElementById('stat-top-cat').textContent = topCat || 'N/A';
        } else {
            document.getElementById('stat-top-cat').textContent = 'N/A';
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