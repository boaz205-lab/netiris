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
    // 1. Get the threshold from the summary file (e.g., 24 hours)
    const staleHours = summary.stale_after_hours || 24; 
    
    // 2. Calculate the age of the data
    const generatedAt = new Date(summary.generated_at).getTime();
    const now = Date.now();
    const ageInHours = (now - generatedAt) / (1000 * 60 * 60);

    // 3. If it's older than the threshold, show the warning
    if (ageInHours > staleHours) {
        const warningDiv = document.createElement('div');
        warningDiv.className = 'stale-data-warning'; // You can style this in main.css
        warningDiv.innerHTML = `
            <strong>⚠️ Data may be out of date.</strong> 
            The last successful update was more than ${staleHours} hours ago. 
            Please check the <a href="/about">GitHub Actions logs</a> for errors.
        `;
        
        // Insert the warning at the top of the dashboard
        const dashboardContainer = document.getElementById('dashboard-container');
        if (dashboardContainer) {
            dashboardContainer.insertBefore(warningDiv, dashboardContainer.firstChild);
        }
    }
}