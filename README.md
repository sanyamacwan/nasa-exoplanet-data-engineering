# 🌌 NASA Exoplanet Discovery Database & Analytics Project

A comprehensive database project demonstrating advanced SQL, Python ETL pipelines, and data analysis skills using NASA's Exoplanet Archive dataset.

## 📋 Project Overview

This project transforms raw NASA exoplanet data into a normalized relational database and performs advanced trend analysis to uncover discovery patterns over time. It showcases end-to-end data engineering skills from data ingestion to analysis and visualization.

## 🎯 Key Features

- **Database Design**: Normalized relational schema with 8 interconnected tables
- **ETL Pipeline**: Python-based data transformation and loading
- **Advanced SQL**: 10+ complex queries using CTEs, window functions, and aggregations
- **Trend Analysis**: Discovery patterns over time with visualizations
- **Data Quality**: Robust error handling and data cleaning

## 🛠️ Tech Stack

- **Database**: PostgreSQL 18
- **Languages**: SQL, Python 3
- **Libraries**: pandas, psycopg2, matplotlib, seaborn
- **Tools**: pgAdmin, Jupyter (optional)


## 🗄️ Database Schema

### Tables

1. **stars** - Host star information
2. **discovery_methods** - Lookup table for discovery methods
3. **facilities** - Discovery facilities/observatories
4. **telescopes** - Telescope information
5. **instruments** - Scientific instruments
6. **planets** - Main planet information
7. **planet_discoveries** - Discovery details (year, method, facility)
8. **planet_measurements** - Physical properties (radius, mass, temperature)

### Key Features

- Normalized design (3NF+)
- Foreign key relationships
- Indexed columns for performance
- Data integrity constraints

## 🚀 Getting Started

### Prerequisites

- **PostgreSQL 18+** installed and running
  - Download from: https://www.postgresql.org/download/
  - Remember your PostgreSQL password (set during installation)
- **Python 3.8+**
- **pip** package manager

### Quick Start (Automated Setup)

The script will:
1. Check prerequisites
2. Set up the database (create tables)
3. Load data from `nasa.csv` (ETL pipeline)
4. Run analysis and generate visualizations

**Password Options:**

You can provide your PostgreSQL password in three ways:

1. **Environment variable (Recommended):**
   ```bash
   # Windows PowerShell
   $env:POSTGRES_PASSWORD="your_password"
   python run_all.py
   
   # Windows CMD
   set POSTGRES_PASSWORD=your_password
   python run_all.py
   
   # Linux/Mac
   export POSTGRES_PASSWORD=your_password
   python run_all.py
   ```

2. **Command line argument:**
   ```bash
   python run_all.py your_password
   ```

3. **Interactive prompt:** (if neither above is used)
   The script will prompt you to enter the password

### Manual Step-by-Step Setup

If you prefer to run steps individually:

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up the database:**
   ```bash
   python scripts/setup_database.py <postgres_password>
   ```

3. **Load the data:**
   ```bash
   python scripts/etl_pipeline.py <postgres_password>
   ```

4. **Run trend analysis:**
   ```bash
   python analysis/discovery_trends_analysis.py <postgres_password>
   ```

### What You'll Get

After running the setup, you'll have:

✅ **PostgreSQL Database** (`exoplanet_db`)
   - 8 normalized tables with ~30,000+ exoplanet records
   - Ready for SQL queries

✅ **5 Visualization Charts** (in `analysis/` folder)
   - Discovery trends over time
   - Method evolution charts
   - Decade comparisons
   - Top facilities analysis
   - Discovery velocity analysis

✅ **Analysis Summary Report**
   - `analysis/ANALYSIS_SUMMARY.md` with key statistics

✅ **SQL Queries Ready to Run**
   - 10+ advanced queries in `database/queries.sql`
   - See `database/README_SQL.md` for how to run queries
   - Quick way: `python database/run_queries.py`

## 📊 Analysis & Insights

### Discovery Trends Queries

The `database/queries.sql` file contains 10 advanced SQL queries demonstrating:

1. **Yearly Discovery Trends** - Planets discovered per year with cumulative counts
2. **Method Trends** - How discovery methods evolved over time
3. **Top Facilities** - Best performing observatories by year
4. **Decade Comparison** - Discovery patterns across decades
5. **Monthly Trends** - Seasonal discovery patterns
6. **Discovery Rate** - Velocity analysis with moving averages
7. **Method Effectiveness** - Comparative method performance
8. **Top Discovery Years** - Best years for exoplanet discovery
9. **Milestones** - Major discovery milestones
10. **Velocity Analysis** - Acceleration of discovery rate

### Visualizations Generated

- **Discovery Trends Over Time** - Yearly and cumulative discoveries
- **Method Trends** - Stacked area chart showing method evolution
- **Decade Comparison** - Bar and pie charts comparing decades
- **Top Facilities** - Horizontal bar chart of top performers
- **Discovery Velocity** - Acceleration analysis with moving averages

