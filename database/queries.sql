-- ============================================
-- Advanced SQL Queries for Exoplanet Discovery Trends Analysis
-- ============================================
-- This file demonstrates advanced SQL techniques including:
-- - Window Functions
-- - CTEs (Common Table Expressions)
-- - Complex Joins
-- - Aggregations
-- - Subqueries
-- - Time Series Analysis
-- ============================================

-- ============================================
-- QUERY 1: Discovery Trends Over Time
-- ============================================
-- Shows number of planets discovered each year with cumulative count
-- Uses: Window Functions (SUM() OVER), CTEs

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
        100.0 * planets_discovered / LAG(planets_discovered) OVER (ORDER BY disc_year),
        2
    ) as year_over_year_growth_pct
FROM yearly_discoveries
ORDER BY disc_year;


-- ============================================
-- QUERY 2: Discovery Method Trends Over Time
-- ============================================
-- Shows how each discovery method performed year by year
-- Uses: Window Functions, PIVOT-like grouping

SELECT 
    pd.disc_year,
    dm.method_name,
    COUNT(*) as discoveries_count,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY pd.disc_year),
        2
    ) as pct_of_year_total
FROM planet_discoveries pd
JOIN discovery_methods dm ON pd.method_id = dm.method_id
WHERE pd.disc_year IS NOT NULL
GROUP BY pd.disc_year, dm.method_name
ORDER BY pd.disc_year DESC, discoveries_count DESC;


-- ============================================
-- QUERY 3: Top Performing Facilities Over Time
-- ============================================
-- Shows which facilities/telescopes discovered most planets each year
-- Uses: Window Functions (ROW_NUMBER), CTEs

WITH facility_performance AS (
    SELECT 
        pd.disc_year,
        f.facility_name,
        COUNT(DISTINCT p.planet_id) as planets_discovered,
        ROW_NUMBER() OVER (
            PARTITION BY pd.disc_year 
            ORDER BY COUNT(DISTINCT p.planet_id) DESC
        ) as rank_in_year
    FROM planet_discoveries pd
    JOIN planets p ON pd.planet_id = p.planet_id
    JOIN facilities f ON pd.facility_id = f.facility_id
    WHERE pd.disc_year IS NOT NULL
        AND f.facility_name IS NOT NULL
    GROUP BY pd.disc_year, f.facility_name
)
SELECT 
    disc_year,
    facility_name,
    planets_discovered,
    rank_in_year
FROM facility_performance
WHERE rank_in_year <= 5  -- Top 5 facilities per year
ORDER BY disc_year DESC, rank_in_year;


-- ============================================
-- QUERY 4: Discovery Trends by Decade
-- ============================================
-- Analyzes discovery patterns by decade with detailed statistics
-- Uses: CTEs, CASE statements, multiple aggregations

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
    ROUND(100.0 * total_planets / SUM(total_planets) OVER (), 2) as pct_of_total
FROM decade_stats
ORDER BY decade;


-- ============================================
-- QUERY 5: Monthly Discovery Trends (Recent Years)
-- ============================================
-- Shows discovery patterns by month for recent years
-- Uses: Date functions, CTEs

WITH monthly_discoveries AS (
    SELECT 
        pd.disc_year,
        CASE 
            WHEN pd.disc_pubdate LIKE '%-01' THEN 'January'
            WHEN pd.disc_pubdate LIKE '%-02' THEN 'February'
            WHEN pd.disc_pubdate LIKE '%-03' THEN 'March'
            WHEN pd.disc_pubdate LIKE '%-04' THEN 'April'
            WHEN pd.disc_pubdate LIKE '%-05' THEN 'May'
            WHEN pd.disc_pubdate LIKE '%-06' THEN 'June'
            WHEN pd.disc_pubdate LIKE '%-07' THEN 'July'
            WHEN pd.disc_pubdate LIKE '%-08' THEN 'August'
            WHEN pd.disc_pubdate LIKE '%-09' THEN 'September'
            WHEN pd.disc_pubdate LIKE '%-10' THEN 'October'
            WHEN pd.disc_pubdate LIKE '%-11' THEN 'November'
            WHEN pd.disc_pubdate LIKE '%-12' THEN 'December'
            ELSE 'Unknown'
        END as discovery_month,
        COUNT(*) as discoveries
    FROM planet_discoveries pd
    WHERE pd.disc_year >= 2020
        AND pd.disc_pubdate IS NOT NULL
    GROUP BY pd.disc_year, discovery_month
)
SELECT 
    disc_year,
    discovery_month,
    discoveries,
    ROUND(
        100.0 * discoveries / SUM(discoveries) OVER (PARTITION BY disc_year),
        2
    ) as pct_of_year
FROM monthly_discoveries
ORDER BY disc_year DESC, 
    CASE discovery_month
        WHEN 'January' THEN 1
        WHEN 'February' THEN 2
        WHEN 'March' THEN 3
        WHEN 'April' THEN 4
        WHEN 'May' THEN 5
        WHEN 'June' THEN 6
        WHEN 'July' THEN 7
        WHEN 'August' THEN 8
        WHEN 'September' THEN 9
        WHEN 'October' THEN 10
        WHEN 'November' THEN 11
        WHEN 'December' THEN 12
        ELSE 13
    END;


-- ============================================
-- QUERY 6: Discovery Rate Analysis
-- ============================================
-- Calculates discovery rate (planets per year) with moving averages
-- Uses: Window Functions (AVG() OVER with ROWS)

WITH yearly_counts AS (
    SELECT 
        disc_year,
        COUNT(*) as planets_discovered
    FROM planet_discoveries
    WHERE disc_year IS NOT NULL
    GROUP BY disc_year
)
SELECT 
    disc_year,
    planets_discovered,
    AVG(planets_discovered) OVER (
        ORDER BY disc_year 
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) as three_year_moving_avg,
    AVG(planets_discovered) OVER (
        ORDER BY disc_year 
        ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
    ) as five_year_moving_avg
FROM yearly_counts
ORDER BY disc_year;


-- ============================================
-- QUERY 7: Method Effectiveness Over Time
-- ============================================
-- Shows how discovery methods' share changed over time
-- Uses: Window Functions, CTEs, Complex Joins

WITH method_yearly AS (
    SELECT 
        pd.disc_year,
        dm.method_name,
        COUNT(*) as discoveries,
        SUM(COUNT(*)) OVER (PARTITION BY pd.disc_year) as total_year_discoveries
    FROM planet_discoveries pd
    JOIN discovery_methods dm ON pd.method_id = dm.method_id
    WHERE pd.disc_year IS NOT NULL
    GROUP BY pd.disc_year, dm.method_name
),
method_trends AS (
    SELECT 
        disc_year,
        method_name,
        discoveries,
        ROUND(100.0 * discoveries / total_year_discoveries, 2) as pct_of_year,
        LAG(discoveries) OVER (
            PARTITION BY method_name 
            ORDER BY disc_year
        ) as prev_year_discoveries
    FROM method_yearly
)
SELECT 
    disc_year,
    method_name,
    discoveries,
    pct_of_year,
    CASE 
        WHEN prev_year_discoveries IS NULL THEN NULL
        WHEN prev_year_discoveries = 0 THEN 999.0
        ELSE ROUND(
            100.0 * (discoveries - prev_year_discoveries) / prev_year_discoveries,
            2
        )
    END as method_growth_pct
FROM method_trends
ORDER BY disc_year DESC, discoveries DESC;


-- ============================================
-- QUERY 8: Top Discovery Years Analysis
-- ============================================
-- Identifies best years for discovery with detailed breakdown
-- Uses: Subqueries, Window Functions, CTEs

WITH year_rankings AS (
    SELECT 
        pd.disc_year,
        COUNT(DISTINCT p.planet_id) as total_planets,
        COUNT(DISTINCT dm.method_id) as methods_count,
        COUNT(DISTINCT f.facility_id) as facilities_count,
        COUNT(DISTINCT CASE WHEN pm.pl_eqt BETWEEN 200 AND 400 THEN p.planet_id END) as potentially_habitable,
        RANK() OVER (ORDER BY COUNT(DISTINCT p.planet_id) DESC) as year_rank
    FROM planet_discoveries pd
    JOIN planets p ON pd.planet_id = p.planet_id
    LEFT JOIN discovery_methods dm ON pd.method_id = dm.method_id
    LEFT JOIN facilities f ON pd.facility_id = f.facility_id
    LEFT JOIN planet_measurements pm ON p.planet_id = pm.planet_id
    WHERE pd.disc_year IS NOT NULL
    GROUP BY pd.disc_year
)
SELECT 
    disc_year,
    year_rank,
    total_planets,
    methods_count,
    facilities_count,
    potentially_habitable,
    ROUND(100.0 * potentially_habitable / NULLIF(total_planets, 0), 2) as habitable_pct
FROM year_rankings
WHERE year_rank <= 10
ORDER BY year_rank;


-- ============================================
-- QUERY 9: Cumulative Discovery Milestones
-- ============================================
-- Shows when we reached major discovery milestones
-- Uses: Window Functions, CASE statements

WITH cumulative AS (
    SELECT 
        pd.disc_year,
        COUNT(DISTINCT p.planet_id) as yearly_discoveries,
        SUM(COUNT(DISTINCT p.planet_id)) OVER (
            ORDER BY pd.disc_year 
            ROWS UNBOUNDED PRECEDING
        ) as cumulative_total
    FROM planet_discoveries pd
    JOIN planets p ON pd.planet_id = p.planet_id
    WHERE pd.disc_year IS NOT NULL
    GROUP BY pd.disc_year
)
SELECT 
    disc_year,
    yearly_discoveries,
    cumulative_total,
    CASE 
        WHEN cumulative_total >= 100 AND 
             LAG(cumulative_total) OVER (ORDER BY disc_year) < 100 
        THEN '100th Planet Milestone'
        WHEN cumulative_total >= 500 AND 
             LAG(cumulative_total) OVER (ORDER BY disc_year) < 500 
        THEN '500th Planet Milestone'
        WHEN cumulative_total >= 1000 AND 
             LAG(cumulative_total) OVER (ORDER BY disc_year) < 1000 
        THEN '1,000th Planet Milestone'
        WHEN cumulative_total >= 2000 AND 
             LAG(cumulative_total) OVER (ORDER BY disc_year) < 2000 
        THEN '2,000th Planet Milestone'
        WHEN cumulative_total >= 5000 AND 
             LAG(cumulative_total) OVER (ORDER BY disc_year) < 5000 
        THEN '5,000th Planet Milestone'
        ELSE NULL
    END as milestone_reached
FROM cumulative
WHERE milestone_reached IS NOT NULL
ORDER BY disc_year;


-- ============================================
-- QUERY 10: Discovery Velocity Analysis
-- ============================================
-- Calculates how fast discoveries are accelerating
-- Uses: Window Functions, Date calculations

SELECT 
    pd.disc_year,
    COUNT(*) as discoveries,
    SUM(COUNT(*)) OVER (ORDER BY pd.disc_year) as cumulative,
    ROUND(
        AVG(COUNT(*)) OVER (
            ORDER BY pd.disc_year 
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ), 
        2
    ) as five_year_avg,
    CASE 
        WHEN pd.disc_year >= 2015 THEN 
            ROUND(
                COUNT(*)::NUMERIC / NULLIF(
                    AVG(COUNT(*)) OVER (
                        ORDER BY pd.disc_year 
                        ROWS BETWEEN 9 PRECEDING AND 4 PRECEDING
                    ), 
                    0
                ), 
                2
            )
        ELSE NULL
    END as growth_factor_vs_previous_period
FROM planet_discoveries pd
WHERE pd.disc_year IS NOT NULL
GROUP BY pd.disc_year
ORDER BY pd.disc_year;

