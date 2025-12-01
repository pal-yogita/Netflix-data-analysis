# Netflix Data Analysis Dashboard

An interactive dashboard for analyzing Netflix content data using Streamlit and Plotly.

## Features

- 📊 **Interactive Visualizations**: Charts and graphs that respond to user interactions
- 🔍 **Advanced Filtering**: Filter by content type, country, rating, and year range
- 📈 **Trend Analysis**: View release patterns over time
- 🎯 **Key Metrics**: Overview of total titles, movies vs TV shows, and more
- 📋 **Data Table**: Browse and download filtered data
- 📱 **Responsive Design**: Works on desktop and mobile devices

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Running the Dashboard

1. Make sure your `netflix_data_cleaned.csv` file is in the same directory
2. Run the dashboard:
```bash
streamlit run dashboard.py
```

3. Open your browser and go to `http://localhost:8501`

## Dashboard Sections

### Key Metrics
- Total number of titles
- Movies vs TV Shows breakdown
- Number of countries represented

### Visualizations
- **Type Distribution**: Pie chart showing Movies vs TV Shows
- **Release Trends**: Line chart showing content releases over time
- **Rating Distribution**: Bar chart of content ratings
- **Country Analysis**: Top countries by content count
- **Genre Analysis**: Most popular genres
- **Monthly Releases**: Release patterns by month
- **Duration Analysis**: Movie duration distribution

### Interactive Features
- Filter by content type (Movie/TV Show)
- Filter by country
- Filter by rating
- Year range slider
- Download filtered data as CSV

## Data Requirements

The dashboard expects a CSV file named `netflix_data_cleaned.csv` with the following columns:
- show_id
- type
- title
- director
- cast
- country
- date_added
- release_year
- rating
- duration
- listed_in
- description
- duration_value
- duration_unit

## Customization

You can easily customize the dashboard by:
- Modifying the color schemes in the plotly charts
- Adding new visualizations
- Changing the layout and styling
- Adding new filters or metrics
