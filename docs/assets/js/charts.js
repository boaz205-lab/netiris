import { CATEGORY_COLORS } from './config.js';

// Store chart instances so we can destroy them before redrawing
let categoryChartInstance = null;
let countryChartInstance = null;

// Helper function to aggregate data by a specific key
function aggregateBy(data, key) {
    const totals = data.reduce((acc, row) => {
        acc[row[key]] = (acc[row[key]] || 0) + row.count;
        return acc;
    }, {});

    // Sort by highest count so charts are readable
    const sortedEntries = Object.entries(totals).sort((a, b) => b[1] - a[1]);
    
    return {
        labels: sortedEntries.map(entry => entry[0]),
        values: sortedEntries.map(entry => entry[1])
    };
}

// Helper to get current theme colors
function getThemeColors() {
    const isDark = document.documentElement.getAttribute('data-md-color-scheme') === 'slate';
    return {
        text: isDark ? '#EBD9C3' : '#5A3A24',
        grid: isDark ? '#31201A' : '#F3E8DA'
    };
}

// Main Draw Function
export function drawCharts(filteredData) {
    const data = Array.isArray(filteredData) ? filteredData : [];
    const publishableData = data.filter(row =>
        !row.low_count && Number.isFinite(row.count)
    );
    const emptyState = document.getElementById('charts-empty-state');
    if (emptyState) emptyState.hidden = publishableData.length > 0;

    const themeColors = getThemeColors();
    const categoryData = aggregateBy(publishableData, 'category');
    const countryData = aggregateBy(publishableData, 'country');

    // --- 1. Category Bar Chart ---
    const ctxCategory = document.getElementById('chart-category');
    if (ctxCategory) {
        if (categoryChartInstance) categoryChartInstance.destroy();

        // Map colors to categories, default to accent color if unknown
        const bgColors = categoryData.labels.map(cat => CATEGORY_COLORS[cat] || '#85573A');

        categoryChartInstance = new Chart(ctxCategory, {
            type: 'bar',
            data: {
                labels: categoryData.labels,
                datasets: [{
                    label: 'Threat Events',
                    data: categoryData.values,
                    backgroundColor: bgColors,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { color: themeColors.text },
                        grid: { color: themeColors.grid }
                    },
                    x: {
                        ticks: { color: themeColors.text },
                        grid: { display: false }
                    }
                }
            }
        });
    }

    // --- 2. Country Doughnut Chart ---
    const ctxCountry = document.getElementById('chart-country');
    if (ctxCountry) {
        if (countryChartInstance) countryChartInstance.destroy();

        countryChartInstance = new Chart(ctxCountry, {
            type: 'doughnut',
            data: {
                labels: countryData.labels,
                datasets: [{
                    data: countryData.values,
                    backgroundColor: [
                        '#85573A', '#5A3A24', '#C8996B', '#4A2E1C', '#EBD9C3', '#31201A'
                    ],
                    borderWidth: 1,
                    borderColor: themeColors.text // Border matches text for contrast
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: themeColors.text }
                    }
                }
            }
        });
    }
}

// Listen for theme changes to update chart text/grid colors without full redraw
const htmlElement = document.documentElement;
const chartThemeObserver = new MutationObserver(() => {
    // If charts exist, we can update their scales/legends here, 
    // but for simplicity, the next filter change will redraw them with new colors.
    // Alternatively, you can call drawCharts(currentFilteredData) here if you store the data globally.
});
chartThemeObserver.observe(htmlElement, { attributes: true });
