Project Name: ShareSansar Stock Indices Scrapper
Date: 2025-12-1 (2082-08-15)

1. Overview:
This project involves scraping stock indices data from the ShareSansar website 
(https://www.sharesansar.com/indices-sub-indices) and storing it in a PostgreSQL 
database. The scraper extracts 20 rows(modified to show all rowa for defaultly selcetd date range on website) of stock market data including index values, 
changes, and turnover information.

Objective:
- Scrape real-time stock indices data from ShareSansar
- Store the scraped data in a PostgreSQL database
- View and analyze the collected data

2. Libraries and Methods used:
| Library | Version | Purpose |
| **Selenium** | 4.15.2 | Browser automation for JavaScript-rendered content |
| **BeautifulSoup4** | 4.12.2 | HTML parsing and data extraction |
| **psycopg2-binary** | 2.9.9 | PostgreSQL database connectivity |
| **webdriver-manager** | 4.0.1 | Automatic ChromeDriver management |
| **requests** | 2.31.0 | HTTP requests (initial attempt) |

Why these Libraries are used description:
## Selenium
Purpose: Automates a real Chrome browser
Why Needed: ShareSansar loads data dynamically using JavaScript
Key Features Used:
- Headless mode (runs without visible browser)
- WebDriverWait (waits for content to load)
- Page source extraction

## BeautifulSoup4
Purpose: Parses HTML and extracts data
Why Needed: Easy navigation of HTML structure
Key Features Used:
- find() - locate specific elements
- find_all() - locate multiple elements
- get_text() - extract text content

## psycopg2
Purpose: Connect and interact with PostgreSQL
Why Needed: Industry-standard PostgreSQL adapter for Python
Key Features Used:
- Parameterized queries (SQL injection prevention)
- Transaction management (commit/rollback)
- Cursor for query execution

Scraping Methods:
Method                      	Description	             Result
Requests + BeautifulSoup	Direct HTTP request	    Failed - No data found
Selenium + BeautifulSoup	Browser automation	    Success - 20 rows scraped

3. Challenges faced and solutions:

Challenge 1: Dynamic Content Not Loading:- The website uses JavaScript to load data dynamically. The requests library
only fetches the initial HTML before JavaScript executes, resulting in no data.
Solution: Selenium runs a real browser that executes JavaScript, allowing us to access
the fully rendered page with all data loaded.

Challenge 2: Identifying Correct Column Indices:- The table had 7 columns, and initially we mapped them incorrectly.Turnover was showing as NULL because we were reading the wrong column.
Solution: Created a debug script to inspect the actual table structure and then mapped the columns correctly

Challenge 3: Data Type Conversion:- Website data contains formatting that can't be directly inserted into database:
Solutions: Created a cleaning function

Challenge 4: Duplicate Records:- Running the scraper multiple times would insert duplicate data.
Solution: Implemented duplicate checking before insertion:

4. Project Structure:
sharesansar-project/
│
├── __ pycache__
├── venv/                   # Virtual environment
├──
├── analyze_website.py      #optional for analyzing the website contents
├── config.py               # Database configuration
├── setup_database.py       # Database table setup
├── scraper.py              # Main scraping script
├── view_data.py            # View data in terminal
│
├──Readme.txt               #Readme file for this project
├── requirements.txt        # Python dependencies
├── scraper.log             # Log file
└── REPORT.md               # This report

5. How to run the Project
Step 1: Setup Environment
# Create virtual environment
python -m venv venv

# Activate
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt

Step 2: Configure Database
Edit config.py with your PostgreSQL credentials

Step 3: Run Scripts
# Create database table
python setup_database.py

# Run scraper
python scraper.py

# View data
python view_data.py

6. Conclusion
This project successfully demonstrates:
Web Scraping: Extracting data from a dynamic JavaScript-based website
Data Processing: Cleaning and converting web data for database storage
Database Operations: Connecting to PostgreSQL and performing CRUD operations
Problem Solving: Overcoming various technical challenges

**Key Learnings:** 
Static scraping (requests) doesn't work for JavaScript-rendered content
Selenium provides a solution for dynamic websites
Proper error handling and logging are essential
Data cleaning is crucial before database insertion
Always check for duplicates to maintain data integrity