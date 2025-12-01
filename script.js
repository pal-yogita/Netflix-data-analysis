// Netflix Dashboard JavaScript
let charts = {};
let currentData = {};

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadFilterOptions();
    loadCharts();
    loadDataTable();
});

// Show/hide loading spinner
function showLoading() {
    document.getElementById('loading').classList.add('show');
}

function hideLoading() {
    document.getElementById('loading').classList.remove('show');
}

// Load basic statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        document.getElementById('total-titles').textContent = stats.total_titles.toLocaleString();
        document.getElementById('movies-count').textContent = stats.movies.toLocaleString();
        document.getElementById('tv-count').textContent = stats.tv_shows.toLocaleString();
        document.getElementById('countries-count').textContent = stats.countries.toLocaleString();
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load filter options
async function loadFilterOptions() {
    try {
        const response = await fetch('/api/filter-options');
        const options = await response.json();
        
        // Populate type filter
        const typeFilter = document.getElementById('type-filter');
        options.types.forEach(type => {
            const option = document.createElement('option');
            option.value = type;
            option.textContent = type;
            typeFilter.appendChild(option);
        });
        
        // Populate country filter
        const countryFilter = document.getElementById('country-filter');
        options.countries.forEach(country => {
            const option = document.createElement('option');
            option.value = country;
            option.textContent = country;
            countryFilter.appendChild(option);
        });
        
        // Populate rating filter
        const ratingFilter = document.getElementById('rating-filter');
        options.ratings.forEach(rating => {
            const option = document.createElement('option');
            option.value = rating;
            option.textContent = rating;
            ratingFilter.appendChild(option);
        });
        
        // Set year range
        document.getElementById('year-min').placeholder = `Min: ${options.years.min}`;
        document.getElementById('year-max').placeholder = `Max: ${options.years.max}`;
        
    } catch (error) {
        console.error('Error loading filter options:', error);
    }
}

// Load all charts
async function loadCharts() {
    showLoading();
    
    try {
        await Promise.all([
            loadTypeChart(),
            loadRatingChart(),
            loadTrendsChart(),
            loadCountryChart(),
            loadGenreChart(),
            loadMonthlyChart(),
            loadDurationChart()
        ]);
    } catch (error) {
        console.error('Error loading charts:', error);
    } finally {
        hideLoading();
    }
}

// Type distribution chart
async function loadTypeChart() {
    const response = await fetch('/api/type-distribution');
    const data = await response.json();
    
    const ctx = document.getElementById('typeChart').getContext('2d');
    
    if (charts.typeChart) {
        charts.typeChart.destroy();
    }
    
    charts.typeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.map(item => item.type),
            datasets: [{
                data: data.map(item => item.count),
                backgroundColor: ['#E50914', '#FF6B6B'],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Rating distribution chart
async function loadRatingChart() {
    const response = await fetch('/api/rating-distribution');
    const data = await response.json();
    
    const ctx = document.getElementById('ratingChart').getContext('2d');
    
    if (charts.ratingChart) {
        charts.ratingChart.destroy();
    }
    
    charts.ratingChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(item => item.rating),
            datasets: [{
                label: 'Count',
                data: data.map(item => item.count),
                backgroundColor: '#E50914',
                borderColor: '#B81D13',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Release trends chart
async function loadTrendsChart() {
    const response = await fetch('/api/release-trends');
    const data = await response.json();
    
    const ctx = document.getElementById('trendsChart').getContext('2d');
    
    if (charts.trendsChart) {
        charts.trendsChart.destroy();
    }
    
    charts.trendsChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [...new Set([...data.movies.map(item => item.year), ...data.tv_shows.map(item => item.year)])].sort(),
            datasets: [
                {
                    label: 'Movies',
                    data: data.movies.map(item => item.count),
                    borderColor: '#E50914',
                    backgroundColor: 'rgba(229, 9, 20, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'TV Shows',
                    data: data.tv_shows.map(item => item.count),
                    borderColor: '#FF6B6B',
                    backgroundColor: 'rgba(255, 107, 107, 0.1)',
                    tension: 0.4,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Country analysis chart
async function loadCountryChart() {
    const response = await fetch('/api/country-analysis');
    const data = await response.json();
    
    const ctx = document.getElementById('countryChart').getContext('2d');
    
    if (charts.countryChart) {
        charts.countryChart.destroy();
    }
    
    charts.countryChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(item => item.country),
            datasets: [{
                label: 'Count',
                data: data.map(item => item.count),
                backgroundColor: '#FF6B6B',
                borderColor: '#E50914',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Genre analysis chart
async function loadGenreChart() {
    const response = await fetch('/api/genre-analysis');
    const data = await response.json();
    
    const ctx = document.getElementById('genreChart').getContext('2d');
    
    if (charts.genreChart) {
        charts.genreChart.destroy();
    }
    
    charts.genreChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(item => item.genre),
            datasets: [{
                label: 'Count',
                data: data.map(item => item.count),
                backgroundColor: '#6C5CE7',
                borderColor: '#5F3DC4',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Monthly releases chart
async function loadMonthlyChart() {
    const response = await fetch('/api/monthly-releases');
    const data = await response.json();
    
    const ctx = document.getElementById('monthlyChart').getContext('2d');
    
    if (charts.monthlyChart) {
        charts.monthlyChart.destroy();
    }
    
    const monthOrder = ['January', 'February', 'March', 'April', 'May', 'June',
                       'July', 'August', 'September', 'October', 'November', 'December'];
    
    charts.monthlyChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: monthOrder,
            datasets: [
                {
                    label: 'Movies',
                    data: monthOrder.map(month => {
                        const item = data.movies.find(m => m.month === month);
                        return item ? item.count : 0;
                    }),
                    backgroundColor: '#E50914'
                },
                {
                    label: 'TV Shows',
                    data: monthOrder.map(month => {
                        const item = data.tv_shows.find(m => m.month === month);
                        return item ? item.count : 0;
                    }),
                    backgroundColor: '#FF6B6B'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Duration analysis chart
async function loadDurationChart() {
    const response = await fetch('/api/duration-analysis');
    const data = await response.json();
    
    const ctx = document.getElementById('durationChart').getContext('2d');
    
    if (charts.durationChart) {
        charts.durationChart.destroy();
    }
    
    charts.durationChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(item => item.duration),
            datasets: [{
                label: 'Count',
                data: data.map(item => item.count),
                backgroundColor: '#20C997',
                borderColor: '#17A2B8',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Load data table
async function loadDataTable() {
    try {
        const response = await fetch('/api/filtered-data');
        const data = await response.json();
        currentData = data;
        
        const tbody = document.getElementById('table-body');
        tbody.innerHTML = '';
        
        data.forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.title}</td>
                <td><span class="badge ${item.type === 'Movie' ? 'bg-primary' : 'bg-warning'}">${item.type}</span></td>
                <td>${item.country}</td>
                <td>${item.rating}</td>
                <td>${item.release_year}</td>
                <td>${item.duration}</td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading data table:', error);
    }
}

// Apply filters
async function applyFilters() {
    showLoading();
    
    const params = new URLSearchParams();
    
    const type = document.getElementById('type-filter').value;
    const country = document.getElementById('country-filter').value;
    const rating = document.getElementById('rating-filter').value;
    const yearMin = document.getElementById('year-min').value;
    const yearMax = document.getElementById('year-max').value;
    
    if (type) params.append('type', type);
    if (country) params.append('country', country);
    if (rating) params.append('rating', rating);
    if (yearMin) params.append('year_min', yearMin);
    if (yearMax) params.append('year_max', yearMax);
    
    try {
        const response = await fetch(`/api/filtered-data?${params}`);
        const data = await response.json();
        currentData = data;
        
        const tbody = document.getElementById('table-body');
        tbody.innerHTML = '';
        
        data.forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.title}</td>
                <td><span class="badge ${item.type === 'Movie' ? 'bg-primary' : 'bg-warning'}">${item.type}</span></td>
                <td>${item.country}</td>
                <td>${item.rating}</td>
                <td>${item.release_year}</td>
                <td>${item.duration}</td>
            `;
            tbody.appendChild(row);
        });
        
        // Update stats based on filtered data
        await updateFilteredStats();
        
    } catch (error) {
        console.error('Error applying filters:', error);
    } finally {
        hideLoading();
    }
}

// Clear filters
function clearFilters() {
    document.getElementById('type-filter').value = '';
    document.getElementById('country-filter').value = '';
    document.getElementById('rating-filter').value = '';
    document.getElementById('year-min').value = '';
    document.getElementById('year-max').value = '';
    
    loadDataTable();
    loadStats();
}

// Update stats based on filtered data
async function updateFilteredStats() {
    try {
        const params = new URLSearchParams();
        
        const type = document.getElementById('type-filter').value;
        const country = document.getElementById('country-filter').value;
        const rating = document.getElementById('rating-filter').value;
        const yearMin = document.getElementById('year-min').value;
        const yearMax = document.getElementById('year-max').value;
        
        if (type) params.append('type', type);
        if (country) params.append('country', country);
        if (rating) params.append('rating', rating);
        if (yearMin) params.append('year_min', yearMin);
        if (yearMax) params.append('year_max', yearMax);
        
        const response = await fetch(`/api/filtered-stats?${params}`);
        const stats = await response.json();
        
        document.getElementById('total-titles').textContent = stats.total_titles.toLocaleString();
        document.getElementById('movies-count').textContent = stats.movies.toLocaleString();
        document.getElementById('tv-count').textContent = stats.tv_shows.toLocaleString();
        document.getElementById('countries-count').textContent = stats.countries.toLocaleString();
    } catch (error) {
        console.error('Error updating filtered stats:', error);
    }
}

// Export data as CSV
function exportData() {
    if (currentData.length === 0) {
        alert('No data to export');
        return;
    }
    
    const headers = ['Title', 'Type', 'Country', 'Rating', 'Release Year', 'Duration'];
    const csvContent = [
        headers.join(','),
        ...currentData.map(item => [
            `"${item.title}"`,
            item.type,
            `"${item.country}"`,
            item.rating,
            item.release_year,
            `"${item.duration}"`
        ].join(','))
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'netflix_data_filtered.csv';
    a.click();
    window.URL.revokeObjectURL(url);
}
