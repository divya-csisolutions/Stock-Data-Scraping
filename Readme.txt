# Step 1: Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Step 2: Test and setup database connection
python setup_database.py

# Step 3: Analyze website (optional)
python analyze_website.py

# Step 4: Run the main scraper
python scraper.py

# Step 5: View the scraped data
python view_data.py
