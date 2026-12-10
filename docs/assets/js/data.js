// Configuration: Where the JSON files live relative to the dashboard page
// In MkDocs, if dashboard.md builds to dashboard/index.html, '../' goes up one level.
const DATA_BASE = '../data/public/'; 

// Global state to hold the fetched data
let loadedData = {
    summary: null,
    cube: null
};

// Function to fetch a JSON file
async function fetchJSON(filename) {
    try {
        const response = await fetch(`${DATA_BASE}${filename}.json`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error(`Error loading ${filename}:`, error);
        return null;
    }
}

// Main function to load all data
export async function loadAllData() {
    console.log("Loading dashboard data...");
    
    // Fetch files in parallel
    const [summary, cube] = await Promise.all([
        fetchJSON('summary'),
        fetchJSON('cube')
    ]);

    if (summary && cube) {
        loadedData.summary = summary;
        loadedData.cube = cube;
        checkStaleData(summary);
        console.log("Data loaded successfully.");
        return loadedData;
    } else {
        console.error("Failed to load dashboard data.");
        return null;
    }
}

// Check if data is older than STALE_AFTER_HOURS
function checkStaleData(summary) {
    // TODO: Implement the stale warning logic here.
    // Compare summary.generated_at with the current time.
    // If it's older than STALE_AFTER_HOURS, show a warning banner to the user.
    console.log("Stale data check: (Implement logic here based on summary.generated_at)");
}