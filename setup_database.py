"""
Database setup script - Creates the stock_indices table with 6 columns
"""

import psycopg2
from config import DB_CONFIG

def setup_database():
    """Create the stock_indices table with 6 columns"""
    
    print("Setting up database...")
    
    try:
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            database=DB_CONFIG['database'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        
        cursor = conn.cursor()
        
        # Drop existing table and create new one
        cursor.execute("DROP TABLE IF EXISTS stock_indices;")
        
        create_table_query = """
            CREATE TABLE stock_indices (
                indices_id INTEGER,
                index_value DECIMAL(15, 2),
                absolute_change DECIMAL(15, 2),
                percentage_change DECIMAL(10, 4),
                total_turnover DECIMAL(20, 2),
                date DATE
            );
        """
        
        cursor.execute(create_table_query)
        conn.commit()
        
        print("✓ Table 'stock_indices' created successfully!")
        print("\nTable structure (6 columns):")
        print("  - indices_id")
        print("  - index_value")
        print("  - absolute_change")
        print("  - percentage_change")
        print("  - total_turnover")
        print("  - date")
        
        cursor.close()
        conn.close()
        print("\n✓ Database setup complete!")
        
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    setup_database()