"""
Script to view scraped data from the database
Updated for 6-column table structure
"""

import psycopg2
from config import DB_CONFIG

def view_data():
    """View all data from stock_indices table"""
    
    print("\n" + "=" * 80)
    print("STOCK INDICES DATA")
    print("=" * 80)
    
    try:
        # Connect to database
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            database=DB_CONFIG['database'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        
        cursor = conn.cursor()
        
        # Query with only the 6 columns that exist in your table
        query = """
            SELECT 
                indices_id,
                index_value,
                absolute_change,
                percentage_change,
                total_turnover,
                date
            FROM stock_indices
            ORDER BY date DESC;
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Check if there's any data
        if len(rows) == 0:
            print("\nNo data found in the table!")
            print("Run the scraper first to collect data.")
        else:
            # Print header
            print(f"\n{'indices_id':<12} {'index_value':<14} {'abs_change':<14} {'pct_change':<14} {'total_turnover':<20} {'date':<12}")
            print(f"{'-'*12} {'-'*14} {'-'*14} {'-'*14} {'-'*20} {'-'*12}")
            
            # Print each row
            for row in rows:
                indices_id = row[0] if row[0] is not None else 'N/A'
                index_value = row[1] if row[1] is not None else 'N/A'
                abs_change = row[2] if row[2] is not None else 'N/A'
                pct_change = row[3] if row[3] is not None else 'N/A'
                turnover = row[4] if row[4] is not None else 'N/A'
                date = row[5] if row[5] is not None else 'N/A'
                
                print(f"{str(indices_id):<12} {str(index_value):<14} {str(abs_change):<14} {str(pct_change):<14} {str(turnover):<20} {str(date):<12}")
        
        print("=" * 80)
        
        # Get total count
        cursor.execute("SELECT COUNT(*) FROM stock_indices;")
        total_count = cursor.fetchone()[0]
        
        # Get date range
        cursor.execute("SELECT MIN(date), MAX(date) FROM stock_indices;")
        date_range = cursor.fetchone()
        
        # Print summary
        print("\nSummary:")
        print(f"  Total records: {total_count}")
        if date_range[0] and date_range[1]:
            print(f"  Date range: {date_range[0]} to {date_range[1]}")
        
        # Close connection
        cursor.close()
        conn.close()
        print("\n✓ Database connection closed.")
        
    except psycopg2.OperationalError as e:
        print(f"\n✗ Connection Error: {e}")
        print("\nMake sure:")
        print("  1. PostgreSQL is running")
        print("  2. Password in config.py is correct")
        
    except psycopg2.ProgrammingError as e:
        print(f"\n✗ SQL Error: {e}")
        print("\nThe table might not exist or has different structure.")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    view_data()