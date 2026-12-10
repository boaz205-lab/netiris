//global state object to hold the user's current choices
//this replaces the need for server-side routing for filters
let currentFilters = {
    region: 'Africa',
    country: 'all',
    category: 'all',
    timeRange: '90d'
};

//Initialize HTML dropdowns
export function initFilters() {
    const regionSelect = document.getElementById('filter-region');
    const categorySelect = document.getElementById('filter-category');
    const timeSelect = document.getElementById('filter-time');

// Listen for changes on any dropdown
    if (regionSelect) {
        regionSelect.addEventListener('change', (e) => {
            currentFilters.region = e.target.value;
            currentFilters.country = 'all'; // Reset country when region changes
            window.dispatchEvent(new Event('filtersChanged'));
        });
    }
    if (categorySelect) {
        categorySelect.addEventListener('change', (e) => {
            currentFilters.category = e.target.value;
            window.dispatchEvent(new Event('filtersChanged'));
        });
    }

    if (timeSelect) {
        timeSelect.addEventListener('change', (e) => {
            currentFilters.timeRange = e.target.value;
            window.dispatchEvent(new Event('filtersChanged'));
        });
    }
}

// filter the raw cube data based on currentFilters
export function getFilteredData(cubeData) {
    return cubeData.filter(row => {
        // 1. Filter by Time Range (e.g., last 30 days)
        // (You will need to implement date math here based on row.date)
        
        // 2. Filter by Region/Country
        if (currentFilters.region !== 'all' && row.continent !== currentFilters.region) return false;
        if (currentFilters.country !== 'all' && row.country !== currentFilters.country) return false;
        
        // 3. Filter by Category
        if (currentFilters.category !== 'all' && row.category !== currentFilters.category) return false;

        return true;
    });
}