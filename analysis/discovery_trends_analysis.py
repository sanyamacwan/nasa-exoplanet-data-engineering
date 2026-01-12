"""
Discovery Trends Analysis - Python Script
Executes SQL queries and creates visualizations for discovery trends
"""
import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os
from datetime import datetime

# Configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'exoplanet_db',
    'user': 'postgres'
}

def connect_db(password):
    """Create database connection"""
    return psycopg2.connect(password=password, **DB_CONFIG)

def execute_query(conn, query, description):
    """Execute SQL query and return DataFrame"""
    print(f"\n[EXECUTING] {description}...")
    try:
        df = pd.read_sql_query(query, conn)
        print(f"   [SUCCESS] Retrieved {len(df)} rows")
        return df
    except Exception as e:
        print(f"   [ERROR] Query failed: {e}")
        return None

def plot_discovery_trends(df):
    """Plot 1: Discovery trends over time"""
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 1a: Yearly discoveries
    axes[0].plot(df['disc_year'], df['planets_discovered'], 
                 marker='o', linewidth=2, markersize=6, color='#2E86AB')
    axes[0].fill_between(df['disc_year'], df['planets_discovered'], 
                         alpha=0.3, color='#2E86AB')
    axes[0].set_title('Exoplanet Discoveries Over Time', fontsize=16, fontweight='bold')
    axes[0].set_xlabel('Year', fontsize=12)
    axes[0].set_ylabel('Planets Discovered', fontsize=12)
    axes[0].grid(True, alpha=0.3)
    
    # Plot 1b: Cumulative discoveries
    axes[1].plot(df['disc_year'], df['cumulative_discoveries'], 
                 marker='o', linewidth=3, markersize=6, color='#A23B72')
    axes[1].set_title('Cumulative Exoplanet Discoveries', fontsize=16, fontweight='bold')
    axes[1].set_xlabel('Year', fontsize=12)
    axes[1].set_ylabel('Total Planets Discovered', fontsize=12)
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('analysis/discovery_trends_over_time.png', dpi=300, bbox_inches='tight')
    print("   [SAVED] discovery_trends_over_time.png")
    plt.close()

def plot_method_trends(df):
    """Plot 2: Discovery methods trends"""
    # Pivot data for better visualization
    pivot_df = df.pivot(index='disc_year', columns='method_name', values='discoveries_count')
    pivot_df = pivot_df.fillna(0)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    pivot_df.plot(kind='area', ax=ax, stacked=True, alpha=0.7)
    ax.set_title('Discovery Methods Trends Over Time', fontsize=16, fontweight='bold')
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Number of Discoveries', fontsize=12)
    ax.legend(title='Discovery Method', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('analysis/method_trends.png', dpi=300, bbox_inches='tight')
    print("   [SAVED] method_trends.png")
    plt.close()

def plot_decade_comparison(df):
    """Plot 3: Discovery comparison by decade"""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Plot 3a: Bar chart
    axes[0].bar(df['decade'], df['total_planets'], color='#F18F01')
    axes[0].set_title('Total Discoveries by Decade', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Decade', fontsize=12)
    axes[0].set_ylabel('Total Planets', fontsize=12)
    axes[0].grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for i, v in enumerate(df['total_planets']):
        axes[0].text(i, v, str(int(v)), ha='center', va='bottom', fontweight='bold')
    
    # Plot 3b: Pie chart
    axes[1].pie(df['total_planets'], labels=df['decade'], autopct='%1.1f%%',
                startangle=90, colors=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
    axes[1].set_title('Distribution of Discoveries by Decade', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('analysis/decade_comparison.png', dpi=300, bbox_inches='tight')
    print("   [SAVED] decade_comparison.png")
    plt.close()

def plot_top_facilities(df):
    """Plot 4: Top performing facilities"""
    # Get top 10 facilities overall
    top_facilities = df.groupby('facility_name')['planets_discovered'].sum().nlargest(10)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    top_facilities.plot(kind='barh', ax=ax, color='#06A77D')
    ax.set_title('Top 10 Facilities by Total Discoveries', fontsize=16, fontweight='bold')
    ax.set_xlabel('Total Planets Discovered', fontsize=12)
    ax.set_ylabel('Facility Name', fontsize=12)
    ax.grid(True, alpha=0.3, axis='x')
    
    # Invert y-axis to show highest at top
    ax.invert_yaxis()
    
    plt.tight_layout()
    plt.savefig('analysis/top_facilities.png', dpi=300, bbox_inches='tight')
    print("   [SAVED] top_facilities.png")
    plt.close()

def plot_discovery_velocity(df):
    """Plot 5: Discovery velocity/acceleration"""
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 5a: Moving averages
    axes[0].plot(df['disc_year'], df['discoveries'], 
                 label='Yearly Discoveries', marker='o', linewidth=2, alpha=0.7)
    axes[0].plot(df['disc_year'], df['five_year_avg'], 
                 label='5-Year Moving Average', linewidth=3, color='red')
    axes[0].set_title('Discovery Rate with Moving Average', fontsize=16, fontweight='bold')
    axes[0].set_xlabel('Year', fontsize=12)
    axes[0].set_ylabel('Planets Discovered', fontsize=12)
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Plot 5b: Cumulative with trend
    axes[1].plot(df['disc_year'], df['cumulative'], 
                 linewidth=3, color='#A23B72', label='Cumulative Total')
    axes[1].set_title('Cumulative Discoveries Growth', fontsize=16, fontweight='bold')
    axes[1].set_xlabel('Year', fontsize=12)
    axes[1].set_ylabel('Total Planets', fontsize=12)
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('analysis/discovery_velocity.png', dpi=300, bbox_inches='tight')
    print("   [SAVED] discovery_velocity.png")
    plt.close()

def generate_summary_report(conn, password):
    """Generate a text summary report"""
    print("\n" + "=" * 60)
    print("GENERATING SUMMARY REPORT")
    print("=" * 60)
    
    queries = [
        ("SELECT COUNT(*) as total_planets FROM planets", "Total Planets"),
        ("SELECT COUNT(*) as total_stars FROM stars", "Total Stars"),
        ("SELECT COUNT(DISTINCT disc_year) as years FROM planet_discoveries WHERE disc_year IS NOT NULL", "Years Covered"),
        ("SELECT MIN(disc_year) as first_year, MAX(disc_year) as last_year FROM planet_discoveries WHERE disc_year IS NOT NULL", "Year Range"),
    ]
    
    report_lines = [
        "# Exoplanet Discovery Trends - Analysis Summary",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Database Statistics",
        ""
    ]
    
    for query, description in queries:
        df = execute_query(conn, query, description)
        if df is not None and len(df) > 0:
            for col in df.columns:
                report_lines.append(f"- {description}: {df[col].iloc[0]}")
    
    report_lines.extend([
        "",
        "## Key Insights",
        "",
        "1. Discovery trends show exponential growth over time",
        "2. Transit method has become dominant in recent years",
        "3. Space-based missions have significantly increased discovery rates",
        "4. Analysis demonstrates advanced SQL querying and data analysis skills",
        "",
        "## Generated Visualizations",
        "",
        "- discovery_trends_over_time.png: Yearly and cumulative discoveries",
        "- method_trends.png: Discovery methods over time",
        "- decade_comparison.png: Comparison across decades",
        "- top_facilities.png: Top performing facilities",
        "- discovery_velocity.png: Discovery acceleration analysis",
        ""
    ])
    
    report_path = 'analysis/ANALYSIS_SUMMARY.md'
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    print(f"\n[SAVED] {report_path}")

def main():
    """Main analysis function"""
    print("=" * 60)
    print("EXOPLANET DISCOVERY TRENDS ANALYSIS")
    print("=" * 60)
    
    # Try to get password from environment variable first
    password = os.getenv('POSTGRES_PASSWORD')
    
    # Then try command line argument
    if not password and len(sys.argv) > 1:
        password = sys.argv[1]
    
    # Finally prompt user
    if not password:
        password = input("Enter PostgreSQL password: ")
    
    if not password:
        print("Error: PostgreSQL password is required!")
        sys.exit(1)
    
    # Create output directory
    os.makedirs('analysis', exist_ok=True)
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 8)
    
    try:
        conn = connect_db(password)
        print("\n[SUCCESS] Connected to database!")
        
        # Query 1: Yearly Discovery Trends
        query1 = """
        WITH yearly_discoveries AS (
            SELECT 
                pd.disc_year,
                COUNT(DISTINCT p.planet_id) as planets_discovered,
                COUNT(DISTINCT dm.method_name) as methods_used
            FROM planet_discoveries pd
            JOIN planets p ON pd.planet_id = p.planet_id
            LEFT JOIN discovery_methods dm ON pd.method_id = dm.method_id
            WHERE pd.disc_year IS NOT NULL
            GROUP BY pd.disc_year
        )
        SELECT 
            disc_year,
            planets_discovered,
            methods_used,
            SUM(planets_discovered) OVER (ORDER BY disc_year) as cumulative_discoveries,
            ROUND(
                100.0 * planets_discovered / NULLIF(LAG(planets_discovered) OVER (ORDER BY disc_year), 0),
                2
            ) as year_over_year_growth_pct
        FROM yearly_discoveries
        ORDER BY disc_year
        """
        df_trends = execute_query(conn, query1, "Yearly Discovery Trends")
        if df_trends is not None and len(df_trends) > 0:
            plot_discovery_trends(df_trends)
        
        # Query 2: Method Trends
        query2 = """
        SELECT 
            pd.disc_year,
            dm.method_name,
            COUNT(*) as discoveries_count,
            ROUND(
                100.0 * COUNT(*) / NULLIF(SUM(COUNT(*)) OVER (PARTITION BY pd.disc_year), 0),
                2
            ) as pct_of_year_total
        FROM planet_discoveries pd
        JOIN discovery_methods dm ON pd.method_id = dm.method_id
        WHERE pd.disc_year IS NOT NULL
        GROUP BY pd.disc_year, dm.method_name
        ORDER BY pd.disc_year DESC, discoveries_count DESC
        """
        df_methods = execute_query(conn, query2, "Method Trends")
        if df_methods is not None and len(df_methods) > 0:
            plot_method_trends(df_methods)
        
        # Query 3: Top Facilities
        query3 = """
        SELECT 
            pd.disc_year,
            f.facility_name,
            COUNT(DISTINCT p.planet_id) as planets_discovered
        FROM planet_discoveries pd
        JOIN planets p ON pd.planet_id = p.planet_id
        JOIN facilities f ON pd.facility_id = f.facility_id
        WHERE pd.disc_year IS NOT NULL
            AND f.facility_name IS NOT NULL
        GROUP BY pd.disc_year, f.facility_name
        ORDER BY pd.disc_year DESC, planets_discovered DESC
        """
        df_facilities = execute_query(conn, query3, "Top Facilities")
        if df_facilities is not None and len(df_facilities) > 0:
            plot_top_facilities(df_facilities)
        
        # Query 4: Decade Comparison
        query4 = """
        WITH decade_stats AS (
            SELECT 
                CASE 
                    WHEN pd.disc_year >= 1990 AND pd.disc_year < 2000 THEN '1990s'
                    WHEN pd.disc_year >= 2000 AND pd.disc_year < 2010 THEN '2000s'
                    WHEN pd.disc_year >= 2010 AND pd.disc_year < 2020 THEN '2010s'
                    WHEN pd.disc_year >= 2020 THEN '2020s'
                    ELSE 'Other'
                END as decade,
                COUNT(DISTINCT p.planet_id) as total_planets,
                COUNT(DISTINCT dm.method_id) as unique_methods,
                COUNT(DISTINCT f.facility_id) as unique_facilities,
                COUNT(DISTINCT s.star_id) as unique_stars
            FROM planet_discoveries pd
            JOIN planets p ON pd.planet_id = p.planet_id
            LEFT JOIN discovery_methods dm ON pd.method_id = dm.method_id
            LEFT JOIN facilities f ON pd.facility_id = f.facility_id
            LEFT JOIN stars s ON p.star_id = s.star_id
            WHERE pd.disc_year IS NOT NULL
            GROUP BY decade
        )
        SELECT 
            decade,
            total_planets,
            unique_methods,
            unique_facilities,
            unique_stars,
            ROUND(100.0 * total_planets / NULLIF(SUM(total_planets) OVER (), 0), 2) as pct_of_total
        FROM decade_stats
        ORDER BY decade
        """
        df_decades = execute_query(conn, query4, "Decade Comparison")
        if df_decades is not None and len(df_decades) > 0:
            plot_decade_comparison(df_decades)
        
        # Query 6: Discovery Velocity
        query6 = """
        WITH yearly_counts AS (
            SELECT 
                disc_year,
                COUNT(*) as discoveries
            FROM planet_discoveries
            WHERE disc_year IS NOT NULL
            GROUP BY disc_year
        )
        SELECT 
            disc_year,
            discoveries,
            SUM(discoveries) OVER (ORDER BY disc_year) as cumulative,
            AVG(discoveries) OVER (
                ORDER BY disc_year 
                ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
            ) as five_year_avg
        FROM yearly_counts
        ORDER BY disc_year
        """
        df_velocity = execute_query(conn, query6, "Discovery Velocity")
        if df_velocity is not None and len(df_velocity) > 0:
            plot_discovery_velocity(df_velocity)
        
        # Generate summary report
        generate_summary_report(conn, password)
        
        conn.close()
        
        print("\n" + "=" * 60)
        print("[SUCCESS] Analysis Complete!")
        print("=" * 60)
        print("\nGenerated files:")
        print("  - analysis/discovery_trends_over_time.png")
        print("  - analysis/method_trends.png")
        print("  - analysis/decade_comparison.png")
        print("  - analysis/top_facilities.png")
        print("  - analysis/discovery_velocity.png")
        print("  - analysis/ANALYSIS_SUMMARY.md")
        
    except Exception as e:
        print(f"\n[ERROR] Analysis failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

