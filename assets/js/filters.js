//global state object to hold the user's current choices
//this replaces the need for server-side routing for filters
let currentFilters = {
    region: 'all',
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
            window.dispatchEvent(new Event('netiris-filters-changed'));
        });
    }
    if (categorySelect) {
        categorySelect.addEventListener('change', (e) => {
            currentFilters.category = e.target.value;
            window.dispatchEvent(new Event('netiris-filters-changed'));
        });
    }

    if (timeSelect) {
        timeSelect.addEventListener('change', (e) => {
            currentFilters.timeRange = e.target.value;
            window.dispatchEvent(new Event('netiris-filters-changed'));
        });
    }
}

// filter the raw cube data based on currentFilters
export function getFilteredData(cubeData) {
    if (!cubeData || cubeData.length === 0) return [];

    // Calculate the cutoff date based on the selected time range
    const now = new Date();
    let cutoffDate = new Date();
    
    if (currentFilters.timeRange === '30d') {
        cutoffDate.setDate(now.getDate() - 30);
    } else if (currentFilters.timeRange === '90d') {
        cutoffDate.setDate(now.getDate() - 90);
    } 
    // If 'all' or '24h', you can add logic here. For now, 30d/90d are standard.

    return cubeData.filter(row => {
        // 1. Filter by Time Range
        const rowDate = new Date(row.date);
        if (rowDate < cutoffDate) return false;

        // 2. Filter by Region (Continent)
        if (currentFilters.region !== 'all' && row.continent !== currentFilters.region) {
            return false;
        }
        
        // 3. Filter by Category
        if (currentFilters.category !== 'all' && row.category !== currentFilters.category) {
            return false;
        }

        return true;
    });
}