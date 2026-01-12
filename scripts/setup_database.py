"""
Setup Exoplanet Database
Creates the database and runs the schema
"""
import psycopg2
from psycopg2 import sql
import sys
import os

def create_database(password):
    """Create the exoplanet_db database"""
    print("=" * 50)
    print("Setting up Exoplanet Database")
    print("=" * 50)
    
    try:
        # Connect to default postgres database to create our database
        print("\n[1/3] Connecting to PostgreSQL...")
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="postgres",
            user="postgres",
            password=password
        )
        conn.autocommit = True  # Required for CREATE DATABASE
        cur = conn.cursor()
        
        # Check if database already exists
        cur.execute("""
            SELECT 1 FROM pg_database WHERE datname = 'exoplanet_db'
        """)
        exists = cur.fetchone()
        
        if exists:
            print("[2/3] Database 'exoplanet_db' already exists.")
            response = input("   Do you want to drop and recreate it? (yes/no): ")
            if response.lower() == 'yes':
                print("   Dropping existing database...")
                cur.execute("DROP DATABASE exoplanet_db")
                print("   Database dropped.")
            else:
                print("   Keeping existing database.")
                cur.close()
                conn.close()
                return True
        
        # Create database
        print("[2/3] Creating database 'exoplanet_db'...")
        cur.execute("CREATE DATABASE exoplanet_db")
        print("   [SUCCESS] Database created!")
        
        cur.close()
        conn.close()
        
        # Now connect to the new database and run schema
        print("[3/3] Creating tables and schema...")
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="exoplanet_db",
            user="postgres",
            password=password
        )
        cur = conn.cursor()
        
        # Read and execute schema file
        schema_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'schema.sql')
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # Execute schema (split by semicolon for multiple statements)
        cur.execute(schema_sql)
        conn.commit()
        
        # Verify tables were created
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cur.fetchall()
        
        print(f"\n   [SUCCESS] Created {len(tables)} tables:")
        for table in tables:
            print(f"      - {table[0]}")
        
        cur.close()
        conn.close()
        
        print("\n" + "=" * 50)
        print("[SUCCESS] Database setup complete!")
        print("=" * 50)
        return True
        
    except psycopg2.errors.DuplicateDatabase:
        print("\n[ERROR] Database already exists!")
        return False
    except Exception as e:
        print(f"\n[ERROR] Setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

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
    
    create_database(password)

