"""
ETL Pipeline for NASA Exoplanet Data
Loads CSV data into normalized PostgreSQL database
"""
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import sys
import os
from tqdm import tqdm

# Configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'exoplanet_db',
    'user': 'postgres'
}

def clean_text(value):
    """Clean text values - remove HTML tags and strip whitespace"""
    if pd.isna(value) or value == '':
        return None
    # Remove HTML tags (basic)
    if isinstance(value, str):
        import re
        value = re.sub(r'<[^>]+>', '', value)
        value = value.strip()
        return value if value else None
    return str(value).strip() if value else None

def safe_int(value):
    """Safely convert to integer"""
    if pd.isna(value) or value == '':
        return None
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None

def safe_float(value):
    """Safely convert to float"""
    if pd.isna(value) or value == '':
        return None
    try:
        val = float(value)
        return val if val != 0 else None
    except (ValueError, TypeError):
        return None

def connect_db(password):
    """Create database connection"""
    return psycopg2.connect(password=password, **DB_CONFIG)

def load_data(password, csv_path='nasa.csv', batch_size=1000):
    """
    Main ETL function
    """
    print("=" * 60)
    print("NASA Exoplanet Data ETL Pipeline")
    print("=" * 60)
    
    # Step 1: Read CSV
    print("\n[STEP 1/7] Reading CSV file...")
    try:
        # Skip comment lines and read CSV
        df = pd.read_csv(csv_path, comment='#', low_memory=False)
        print(f"   Loaded {len(df):,} rows, {len(df.columns)} columns")
    except Exception as e:
        print(f"   [ERROR] Failed to read CSV: {e}")
        return False
    
    # Step 2: Connect to database
    print("\n[STEP 2/7] Connecting to database...")
    try:
        conn = connect_db(password)
        cur = conn.cursor()
        print("   [SUCCESS] Connected!")
    except Exception as e:
        print(f"   [ERROR] Connection failed: {e}")
        return False
    
    # Step 3: Load Facilities
    print("\n[STEP 3/7] Loading facilities...")
    facilities_map = {}  # facility_name -> facility_id
    facilities = df[['disc_facility', 'disc_locale']].drop_duplicates()
    facilities = facilities[facilities['disc_facility'].notna()]
    
    for _, row in facilities.iterrows():
        facility_name = clean_text(row['disc_facility'])
        locale = clean_text(row['disc_locale'])
        
        if facility_name:
            cur.execute("""
                INSERT INTO facilities (facility_name, locale)
                VALUES (%s, %s)
                ON CONFLICT (facility_name) DO UPDATE SET locale = EXCLUDED.locale
                RETURNING facility_id
            """, (facility_name, locale))
            facility_id = cur.fetchone()[0]
            facilities_map[facility_name] = facility_id
    
    conn.commit()
    print(f"   Loaded {len(facilities_map)} facilities")
    
    # Step 4: Load Telescopes
    print("\n[STEP 4/7] Loading telescopes...")
    telescopes_map = {}  # (telescope_name, facility_name) -> telescope_id
    
    telescopes = df[['disc_telescope', 'disc_facility']].drop_duplicates()
    telescopes = telescopes[telescopes['disc_telescope'].notna()]
    
    for _, row in telescopes.iterrows():
        telescope_name = clean_text(row['disc_telescope'])
        facility_name = clean_text(row['disc_facility'])
        facility_id = facilities_map.get(facility_name) if facility_name else None
        
        if telescope_name:
            cur.execute("""
                INSERT INTO telescopes (telescope_name, facility_id)
                VALUES (%s, %s)
                ON CONFLICT (telescope_name) DO UPDATE SET facility_id = EXCLUDED.facility_id
                RETURNING telescope_id
            """, (telescope_name, facility_id))
            telescope_id = cur.fetchone()[0]
            telescopes_map[telescope_name] = telescope_id
    
    conn.commit()
    print(f"   Loaded {len(telescopes_map)} telescopes")
    
    # Step 5: Load Instruments
    print("\n[STEP 5/7] Loading instruments...")
    instruments_map = {}  # instrument_name -> instrument_id
    
    instruments = df[['disc_instrument', 'disc_telescope']].drop_duplicates()
    instruments = instruments[instruments['disc_instrument'].notna()]
    
    for _, row in instruments.iterrows():
        instrument_name = clean_text(row['disc_instrument'])
        telescope_name = clean_text(row['disc_telescope'])
        telescope_id = telescopes_map.get(telescope_name) if telescope_name else None
        
        if instrument_name:
            cur.execute("""
                INSERT INTO instruments (instrument_name, telescope_id)
                VALUES (%s, %s)
                ON CONFLICT (instrument_name) DO UPDATE SET telescope_id = EXCLUDED.telescope_id
                RETURNING instrument_id
            """, (instrument_name, telescope_id))
            instrument_id = cur.fetchone()[0]
            instruments_map[instrument_name] = instrument_id
    
    conn.commit()
    print(f"   Loaded {len(instruments_map)} instruments")
    
    # Step 6: Load Stars
    print("\n[STEP 6/7] Loading stars...")
    stars_map = {}  # hostname -> star_id
    
    stars_data = df[['hostname', 'hd_name', 'hip_name', 'tic_id', 
                     'gaia_dr2_id', 'gaia_dr3_id', 'sy_snum', 'sy_pnum', 'sy_mnum', 'cb_flag']].drop_duplicates('hostname')
    
    star_records = []
    for _, row in stars_data.iterrows():
        hostname = clean_text(row['hostname'])
        if hostname:
            star_records.append((
                hostname,
                clean_text(row['hd_name']),
                clean_text(row['hip_name']),
                clean_text(row['tic_id']),
                clean_text(row['gaia_dr2_id']),
                clean_text(row['gaia_dr3_id']),
                safe_int(row['sy_snum']),
                safe_int(row['sy_pnum']),
                safe_int(row['sy_mnum']),
                safe_int(row['cb_flag'])
            ))
    
    # Batch insert stars
    if star_records:
        execute_values(cur, """
            INSERT INTO stars (hostname, hd_name, hip_name, tic_id, gaia_dr2_id, gaia_dr3_id,
                             sy_snum, sy_pnum, sy_mnum, cb_flag)
            VALUES %s
            ON CONFLICT (hostname) DO UPDATE SET
                hd_name = EXCLUDED.hd_name,
                sy_pnum = EXCLUDED.sy_pnum
            RETURNING star_id, hostname
        """, star_records)
        
        # Build map
        for star_id, hostname in cur.fetchall():
            stars_map[hostname] = star_id
    
    conn.commit()
    print(f"   Loaded {len(stars_map)} stars")
    
    # Step 7: Load Planets, Discoveries, and Measurements
    print("\n[STEP 7/7] Loading planets, discoveries, and measurements...")
    
    # Get discovery methods map
    cur.execute("SELECT method_id, method_name FROM discovery_methods")
    methods_map = {row[1]: row[0] for row in cur.fetchall()}
    
    planets_count = 0
    discoveries_count = 0
    measurements_count = 0
    errors = 0
    
    # Process in batches
    for i in tqdm(range(0, len(df), batch_size), desc="   Processing batches"):
        batch = df.iloc[i:i+batch_size]
        
        for _, row in batch.iterrows():
            try:
                # Get star_id
                hostname = clean_text(row['hostname'])
                star_id = stars_map.get(hostname) if hostname else None
                
                if not star_id:
                    errors += 1
                    continue
                
                # Insert planet
                pl_name = clean_text(row['pl_name'])
                if not pl_name:
                    continue
                
                cur.execute("""
                    INSERT INTO planets (pl_name, pl_letter, star_id, default_flag, soltype, pl_controv_flag)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (pl_name) DO UPDATE SET
                        default_flag = EXCLUDED.default_flag,
                        soltype = EXCLUDED.soltype
                    RETURNING planet_id
                """, (
                    pl_name,
                    clean_text(row['pl_letter']),
                    star_id,
                    safe_int(row['default_flag']) or 0,
                    clean_text(row['soltype']),
                    safe_int(row['pl_controv_flag']) or 0
                ))
                
                planet_id = cur.fetchone()[0]
                planets_count += 1
                
                # Insert discovery
                method_name = clean_text(row['discoverymethod'])
                method_id = methods_map.get(method_name) if method_name else None
                facility_name = clean_text(row['disc_facility'])
                facility_id = facilities_map.get(facility_name) if facility_name else None
                telescope_name = clean_text(row['disc_telescope'])
                telescope_id = telescopes_map.get(telescope_name) if telescope_name else None
                instrument_name = clean_text(row['disc_instrument'])
                instrument_id = instruments_map.get(instrument_name) if instrument_name else None
                
                cur.execute("""
                    INSERT INTO planet_discoveries (
                        planet_id, method_id, disc_year, disc_refname, disc_pubdate, disc_locale,
                        facility_id, telescope_id, instrument_id,
                        rv_flag, pul_flag, ptv_flag, tran_flag, ast_flag, obm_flag,
                        micro_flag, etv_flag, ima_flag, dkin_flag
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    planet_id, method_id, safe_int(row['disc_year']),
                    clean_text(row['disc_refname']), clean_text(row['disc_pubdate']),
                    clean_text(row['disc_locale']), facility_id, telescope_id, instrument_id,
                    safe_int(row['rv_flag']) or 0, safe_int(row['pul_flag']) or 0,
                    safe_int(row['ptv_flag']) or 0, safe_int(row['tran_flag']) or 0,
                    safe_int(row['ast_flag']) or 0, safe_int(row['obm_flag']) or 0,
                    safe_int(row['micro_flag']) or 0, safe_int(row['etv_flag']) or 0,
                    safe_int(row['ima_flag']) or 0, safe_int(row['dkin_flag']) or 0
                ))
                discoveries_count += 1
                
                # Insert measurements (only if we have at least one measurement)
                if (pd.notna(row.get('pl_rade')) or pd.notna(row.get('pl_masse')) or 
                    pd.notna(row.get('pl_orbper')) or pd.notna(row.get('pl_eqt'))):
                    cur.execute("""
                        INSERT INTO planet_measurements (
                            planet_id, pl_orbper, pl_orbpererr1, pl_orbpererr2,
                            pl_orbsmax, pl_orbsmaxerr1, pl_orbsmaxerr2,
                            pl_orbeccen, pl_orbeccenerr1, pl_orbeccenerr2,
                            pl_rade, pl_radeerr1, pl_radeerr2,
                            pl_radj, pl_radjerr1, pl_radjerr2,
                            pl_masse, pl_masseerr1, pl_masseerr2,
                            pl_massj, pl_massjerr1, pl_massjerr2,
                            pl_dens, pl_denserr1, pl_denserr2,
                            pl_insol, pl_insolerr1, pl_insolerr2,
                            pl_eqt, pl_eqterr1, pl_eqterr2,
                            pl_refname
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        planet_id,
                        safe_float(row.get('pl_orbper')), safe_float(row.get('pl_orbpererr1')), safe_float(row.get('pl_orbpererr2')),
                        safe_float(row.get('pl_orbsmax')), safe_float(row.get('pl_orbsmaxerr1')), safe_float(row.get('pl_orbsmaxerr2')),
                        safe_float(row.get('pl_orbeccen')), safe_float(row.get('pl_orbeccenerr1')), safe_float(row.get('pl_orbeccenerr2')),
                        safe_float(row.get('pl_rade')), safe_float(row.get('pl_radeerr1')), safe_float(row.get('pl_radeerr2')),
                        safe_float(row.get('pl_radj')), safe_float(row.get('pl_radjerr1')), safe_float(row.get('pl_radjerr2')),
                        safe_float(row.get('pl_masse')), safe_float(row.get('pl_masseerr1')), safe_float(row.get('pl_masseerr2')),
                        safe_float(row.get('pl_massj')), safe_float(row.get('pl_massjerr1')), safe_float(row.get('pl_massjerr2')),
                        safe_float(row.get('pl_dens')), safe_float(row.get('pl_denserr1')), safe_float(row.get('pl_denserr2')),
                        safe_float(row.get('pl_insol')), safe_float(row.get('pl_insolerr1')), safe_float(row.get('pl_insolerr2')),
                        safe_float(row.get('pl_eqt')), safe_float(row.get('pl_eqterr1')), safe_float(row.get('pl_eqterr2')),
                        clean_text(row.get('pl_refname'))
                    ))
                    measurements_count += 1
                
                # Commit every batch
                if (planets_count + discoveries_count + measurements_count) % 500 == 0:
                    conn.commit()
                    
            except Exception as e:
                errors += 1
                if errors <= 5:  # Only print first 5 errors
                    print(f"\n   Warning: Error processing row: {e}")
                continue
    
    # Final commit
    conn.commit()
    
    # Summary
    print(f"\n   [SUCCESS] ETL Complete!")
    print(f"   - Planets loaded: {planets_count:,}")
    print(f"   - Discoveries loaded: {discoveries_count:,}")
    print(f"   - Measurements loaded: {measurements_count:,}")
    if errors > 0:
        print(f"   - Errors/Skipped: {errors:,}")
    
    cur.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("[SUCCESS] ETL Pipeline Complete!")
    print("=" * 60)
    return True

if __name__ == "__main__":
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
    
    csv_path = sys.argv[2] if len(sys.argv) > 2 else 'nasa.csv'
    load_data(password, csv_path)

