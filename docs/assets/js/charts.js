// Store chart instances so we can destroy them later
let categoryChartInstance = null;
let countryChartInstance = null;

// Function to draw the charts
export function drawCharts(filteredData) {
    if (!filteredData || filteredData.length === 0) return;

    // 1. Aggregate data for charts (e.g., sum counts by category)
    // TODO: Write a helper function to reduce the filteredData array into 
    // labels (e.g., ['Phishing', 'Malware']) and data (e.g., [500, 300]).
    
    const labels = ['Category A', 'Category B']; // Placeholder
    const dataValues = [100, 200]; // Placeholder

    // 2. Draw Category Chart
    const ctxCategory = document.getElementById('chart-category').getContext('2d');
    
    // Destroy old chart if it exists
    if (categoryChartInstance) {
        categoryChartInstance.destroy();
    }

    categoryChartInstance = new Chart(ctxCategory, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Threat Events',
                data: dataValues,
                backgroundColor: '#85573A', // TODO: Use NetIris colors
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            }
        }
    });

    // TODO: Repeat the same logic for the Country Chart using 'chart-country'
}