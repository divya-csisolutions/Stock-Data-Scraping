
#Script to analyze the ShareSansar website structure


import requests
from bs4 import BeautifulSoup

def analyze_website():
    url = "https://www.sharesansar.com/indices-sub-indices"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all tables
        tables = soup.find_all('table')
        print(f"\nNumber of tables found: {len(tables)}")
        
        # Look for specific classes or IDs
        for i, table in enumerate(tables):
            print(f"\nTable {i+1}:")
            print(f"Class: {table.get('class')}")
            print(f"ID: {table.get('id')}")
            
            # Print first few rows
            rows = table.find_all('tr')[:3]
            for row in rows:
                cells = row.find_all(['th', 'td'])
                print([cell.get_text(strip=True) for cell in cells])
        
        # Save HTML for inspection
        with open('page_source.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print("\nPage source saved to page_source.html")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    analyze_website()