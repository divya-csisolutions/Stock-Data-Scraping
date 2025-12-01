"""
ShareSansar Stock Indices Scraper
Scrapes ALL available rows for NEPSE Index using Selenium
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

import psycopg2
from psycopg2 import Error
from datetime import datetime
import logging
import re
import time

from config import DB_CONFIG

# ============================================
# LOGGING SETUP
# ============================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("scraper.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

# ============================================
# DATABASE CLASS
# ============================================


class DatabaseManager:
    """Handles all database operations"""

    def __init__(self, config):
        self.config = config
        self.connection = None
        self.cursor = None

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(
                host=self.config["host"],
                database=self.config["database"],
                user=self.config["user"],
                password=self.config["password"],
                port=self.config["port"],
            )
            self.cursor = self.connection.cursor()
            logger.info("Successfully connected to PostgreSQL database")
            return True
        except Error as e:
            logger.error(f"Error connecting to database: {e}")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    def insert_data(self, data):
        """Insert scraped data into database"""
        insert_query = """
            INSERT INTO stock_indices 
            (indices_id, index_value, absolute_change, percentage_change, total_turnover, date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        try:
            self.cursor.execute(
                insert_query,
                (
                    data["indices_id"],
                    data["index_value"],
                    data["absolute_change"],
                    data["percentage_change"],
                    data["total_turnover"],
                    data["date"],
                ),
            )
            self.connection.commit()
            return True
        except Error as e:
            logger.error(f"Error inserting data: {e}")
            self.connection.rollback()
            return False

    def check_duplicate(self, index_value, date):
        """Check if record already exists"""
        query = """
            SELECT COUNT(*) FROM stock_indices 
            WHERE index_value = %s AND date = %s
        """
        try:
            self.cursor.execute(query, (index_value, date))
            count = self.cursor.fetchone()[0]
            return count > 0
        except Error as e:
            logger.error(f"Error checking duplicate: {e}")
            return False


# ============================================
# SCRAPER CLASS
# ============================================


class ShareSansarScraper:
    """Handles web scraping using Selenium (all pages & full date range)"""

    def __init__(self):
        self.url = "https://www.sharesansar.com/indices-sub-indices"
        self.driver = None

    def setup_driver(self):
        """Setup Chrome WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        logger.info("Chrome WebDriver initialized")

    def clean_numeric(self, value):
        """Clean and convert numeric strings"""
        if value is None or value == "" or value == "-" or value == "N/A":
            return None

        cleaned = value.replace(",", "").replace("%", "").strip()

        if "(" in cleaned and ")" in cleaned:
            cleaned = "-" + cleaned.replace("(", "").replace(")", "")

        cleaned = re.sub(r"[^\d.\-]", "", cleaned)

        if cleaned == "" or cleaned == "-":
            return None

        try:
            return float(cleaned)
        except ValueError:
            logger.warning(f"Could not convert '{value}' to number")
            return None

    def parse_date(self, date_str):
        """Parse date string to date object"""
        try:
            return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
        except Exception:
            return datetime.now().date()

    # ---------- NEW: apply full date range filter ----------

    def apply_date_range_and_search(self, from_date="2000-10-01", to_date=None):
        """
        Set From Date and To Date, then click Search.
        Uses XPATH based on label text so it doesn't depend on specific IDs.
        """
        if to_date is None:
            to_date = datetime.today().strftime("%Y-%m-%d")

        wait = WebDriverWait(self.driver, 20)

        # From Date input
        from_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//label[contains(., 'From Date')]/following::input[1]")
            )
        )
        to_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//label[contains(., 'To Date')]/following::input[1]")
            )
        )

        # Set values via JS (works even if input is readonly)
        self.driver.execute_script(
            "arguments[0].value = arguments[1];", from_input, from_date
        )
        self.driver.execute_script(
            "arguments[0].value = arguments[1];", to_input, to_date
        )

        # Click Search button
        search_btn = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Search') or contains(., 'search')]")
            )
        )
        search_btn.click()
        logger.info(f"Applied date range: {from_date} to {to_date}")

        # Wait for table to refresh
        wait.until(EC.presence_of_element_located((By.ID, "myTable")))
        time.sleep(2)

    # ---------- parsing one page ----------

    def parse_current_page(self):
        """Parse the currently visible page into a list of records"""
        data_list = []
        soup = BeautifulSoup(self.driver.page_source, "html.parser")

        table = soup.find("table", id="myTable")
        if not table:
            return data_list

        tbody = table.find("tbody")
        if tbody:
            rows = tbody.find_all("tr")
        else:
            rows = table.find_all("tr")[1:]

        logger.info(f"Found {len(rows)} rows on this page")

        for row in rows:
            cells = row.find_all("td")

            if len(cells) >= 7:
                try:
                    # Col 0: S.N. (skip)
                    index_value = self.clean_numeric(cells[1].get_text(strip=True))
                    absolute_change = self.clean_numeric(cells[2].get_text(strip=True))
                    percentage_change = self.clean_numeric(cells[3].get_text(strip=True))
                    total_turnover = self.clean_numeric(cells[5].get_text(strip=True))
                    date = self.parse_date(cells[6].get_text(strip=True))

                    if index_value is None:
                        continue

                    data = {
                        "indices_id": 2,  # your chosen ID
                        "index_value": index_value,
                        "absolute_change": absolute_change,
                        "percentage_change": percentage_change,
                        "total_turnover": total_turnover,
                        "date": date,
                    }

                    data_list.append(data)
                except Exception as e:
                    logger.warning(f"Error parsing row: {e}")
                    continue

        return data_list

    # ---------- NEW: iterate through ALL pages ----------

    def scrape_all_pages(self):
        """Scrape all pages after setting full date range."""
        self.setup_driver()
        all_data = []

        try:
            logger.info(f"Opening {self.url}")
            self.driver.get(self.url)

            wait = WebDriverWait(self.driver, 20)

            # 1) Apply full date range (from 2011-03-27 or earlier)
            try:
                from_input = wait.until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//label[contains(., 'From Date')]/following::input[1]")
                    )
                )
                to_input = wait.until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//label[contains(., 'To Date')]/following::input[1]")
                    )
                )

                from_date = "2011-03-27"   # or "2000-10-01" to be safe
                to_date = datetime.today().strftime("%Y-%m-%d")

                # set via JS (in case inputs are readonly)
                self.driver.execute_script("arguments[0].value = arguments[1];", from_input, from_date)
                self.driver.execute_script("arguments[0].value = arguments[1];", to_input, to_date)

                search_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(., 'Search') or contains(., 'search')]")
                    )
                )
                search_btn.click()
                logger.info(f"Applied date range {from_date} to {to_date}")
                wait.until(EC.presence_of_element_located((By.ID, "myTable")))
                time.sleep(2)
            except Exception as e:
                logger.warning(f"Could not apply date filter: {e}")

            # 2) Change “Show entries” to 50
            try:
                dropdown = Select(
                    wait.until(EC.presence_of_element_located((By.NAME, "myTable_length")))
                )
                dropdown.select_by_value("50")
                logger.info("Changed 'Show entries' to 50")
                time.sleep(2)
            except Exception as e:
                logger.warning(f"Could not change entries dropdown: {e}")

            # 3) Pagination loop
            page_number = 1
            while True:
                logger.info(f"Scraping page {page_number} ...")

                # Optional: log DataTables info text
                try:
                    info_text = self.driver.find_element(By.CLASS_NAME, "dataTables_info").text
                    logger.info(f"Info: {info_text}")
                except Exception:
                    pass

                # Parse current page
                page_data = self.parse_current_page()
                if not page_data:
                    logger.info("No rows found on this page, stopping.")
                    break

                all_data.extend(page_data)
                logger.info(
                    f"Page {page_number}: {len(page_data)} records, total so far: {len(all_data)}"
                )

                # Locate Next button each time (fresh element)
                try:
                    next_btn = self.driver.find_element(By.ID, "myTable_next")
                except NoSuchElementException:
                    logger.info("No Next button found – probably only one page.")
                    break

                classes = next_btn.get_attribute("class") or ""
                if "disabled" in classes:
                    logger.info("Next button is disabled – reached last page.")
                    break

                # Remember a row from current page so we can wait for it to go stale
                try:
                    first_row = self.driver.find_element(By.CSS_SELECTOR, "#myTable tbody tr")
                except NoSuchElementException:
                    first_row = None

                # Click Next
                try:
                    self.driver.execute_script("arguments[0].click();", next_btn)
                except StaleElementReferenceException:
                    # If it went stale right as we clicked, refind and retry once
                    logger.info("Next button went stale, refinding...")
                    try:
                        next_btn = self.driver.find_element(By.ID, "myTable_next")
                        self.driver.execute_script("arguments[0].click();", next_btn)
                    except Exception as e:
                        logger.warning(f"Failed to click Next after refinding: {e}")
                        break

                # Wait for old rows to disappear (prevents stale element issues)
                if first_row is not None:
                    try:
                        wait.until(EC.staleness_of(first_row))
                    except Exception:
                        time.sleep(1.5)
                else:
                    time.sleep(1.5)

                page_number += 1

            logger.info(f"Total records scraped from all pages: {len(all_data)}")
            return all_data

        except Exception as e:
            logger.error(f"Error during pagination: {e}")
            # return what we have so far instead of losing everything
            return all_data

        finally:
            if self.driver:
                self.driver.quit()
                logger.info("Browser closed")

    def scrape(self):
        """Public method used in main()"""
        return self.scrape_all_pages()


# ============================================
# MAIN FUNCTION
# ============================================


def main():
    """Main execution function"""
    logger.info("=" * 60)
    logger.info("Starting ShareSansar FULL scraper (all pages, full date range)")
    logger.info("=" * 60)

    db = DatabaseManager(DB_CONFIG)

    if not db.connect():
        logger.error("Failed to connect to database. Exiting.")
        return

    try:
        scraper = ShareSansarScraper()
        data_list = scraper.scrape()

        if not data_list:
            logger.error("No data scraped")
            return

        logger.info(f"Inserting {len(data_list)} records into database...")

        inserted_count = 0
        skipped_count = 0

        for data in data_list:
            if db.check_duplicate(data["index_value"], data["date"]):
                skipped_count += 1
                continue

            if db.insert_data(data):
                inserted_count += 1

        logger.info("=" * 60)
        logger.info("Scraping Complete!")
        logger.info(f"Total scraped: {len(data_list)}")
        logger.info(f"Inserted: {inserted_count}")
        logger.info(f"Skipped (duplicates): {skipped_count}")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        db.disconnect()


if __name__ == "__main__":
    main()