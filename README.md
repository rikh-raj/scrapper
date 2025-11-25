# Google Maps Business Scraper

A Python web scraping tool that extracts local business information from Google Maps and exports it to Excel, CSV, or JSON format.

## Features

- Scrapes business information from Google Maps search results
- Extracts comprehensive data including:
  - Business Name
  - Business Type/Category
  - Rating (stars)
  - Number of Reviews
  - Website (Yes/No)
  - Website Link
  - Address
  - Contact Number
  - Hours of Operation
  - Price Range
  - Business Description
  - Coordinates (Latitude/Longitude)
- Multiple export formats: Excel (.xlsx), CSV (.csv), or JSON (.json)
- Automatic retry mechanism for failed scrapes
- Improved error handling and logging
- Efficient link extraction

## Requirements

- Python 3.7 or higher
- Chrome browser installed
- Internet connection

## Installation

1. Clone or download this repository

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the scraper:**
```bash
python google_maps_scraper.py
```

### Interactive Mode

The script will prompt you for:
- **Business type or search query**: e.g., "restaurants", "dentists", "coffee shops"
- **Location**: e.g., "New York, NY", "London, UK", "Los Angeles, CA"
- **Maximum number of businesses**: How many businesses to scrape (default: 20)
- **Headless mode**: Run browser in background (y/n, default: n)
- **Export format**: Choose Excel (1), CSV (2), or JSON (3)
- **Filename**: Name for the output file

### Example Run

```
Google Maps Business Scraper
========================================
Enter business type or search query: restaurants
Enter location: New York, NY
Enter maximum number of businesses to scrape: 30
Run in headless mode? (y/n, default: n): n

Found 30 businesses. Starting to scrape details...
Scraping business 1/30...
Scraping business 2/30...
...

Choose export format:
1. Excel (.xlsx)
2. CSV (.csv)
3. JSON (.json)
Enter choice (1-3, default: 1): 1

Enter filename (default: 'businesses.xlsx'): ny_restaurants.xlsx

==================================================
Summary:
==================================================
Total businesses scraped: 30
Businesses with website: 25
Businesses with rating: 28
Businesses with hours: 27
Businesses without website: 5
```

### Programmatic Usage

You can also use the scraper in your own Python code:

```python
from google_maps_scraper import GoogleMapsScraper

# Create scraper instance
scraper = GoogleMapsScraper(headless=False, max_retries=3)

try:
    # Search and scrape
    scraper.search_businesses("restaurants", "New York, NY", max_results=20)
    
    # Save to different formats
    scraper.save_to_excel("restaurants.xlsx")
    scraper.save_to_csv("restaurants.csv")
    scraper.save_to_json("restaurants.json")
    
    # Or use the unified save method
    scraper.save("output.xlsx", format="excel")
    scraper.save("output.csv", format="csv")
    scraper.save("output.json", format="json")
    
finally:
    scraper.close()
```

## Output

The scraper generates files with the following data fields:

| Field | Description |
|-------|-------------|
| **Name** | Business name |
| **Business Type** | Category/type of business |
| **Rating** | Star rating (e.g., "4.5") |
| **Number of Reviews** | Total number of reviews |
| **Website** | "Yes" or "No" |
| **Website Link** | URL if available |
| **Address** | Full address |
| **Contact No** | Phone number if available |
| **Hours** | Operating hours |
| **Price Range** | Price indicator (e.g., "$", "$$") |
| **Description** | Business description/about |
| **Latitude** | Geographic latitude |
| **Longitude** | Geographic longitude |

**Note:** Not all businesses will have complete information. Empty fields are left blank.

## Important Notes

1. **Rate Limiting**: The scraper includes delays between requests to be respectful to Google's servers. Scraping too aggressively may result in IP blocking.

2. **Retry Mechanism**: The scraper automatically retries failed scrapes up to 3 times (configurable). This helps handle temporary network issues or page load problems.

3. **Google Maps Changes**: Google Maps frequently updates its interface. If the scraper stops working, the selectors may need to be updated.

4. **Legal Considerations**: 
   - Make sure you comply with Google's Terms of Service
   - Consider using the official Google Places API for production use
   - This tool is for educational purposes

5. **ChromeDriver**: The script automatically downloads the appropriate ChromeDriver using `webdriver-manager`. Make sure Chrome browser is installed.

6. **Headless Mode**: Running in headless mode is faster but may be more easily detected. Use regular mode for more reliable results.

7. **Export Formats**: 
   - **Excel**: Best for viewing in spreadsheet applications
   - **CSV**: Universal format, easy to import into databases
   - **JSON**: Best for programmatic use and data processing

## Troubleshooting

### ChromeDriver Issues
If you encounter ChromeDriver errors:

**"Exec format error" or permission errors:**
- The script now automatically fixes permission issues
- If the error persists, try clearing the ChromeDriver cache:
  ```bash
  rm -rf ~/.wdm/drivers/chromedriver
  ```
  Then run the script again - it will re-download ChromeDriver

**Other ChromeDriver issues:**
- Make sure Chrome browser is up to date
- The script should auto-download the correct driver version
- On macOS, ensure you're using the ARM64 version if you have an Apple Silicon Mac

### No Results Found
- Check your internet connection
- Verify the search query and location are correct
- Try running without headless mode

### Missing Data
Some businesses may not have complete information (website, phone number, rating, etc.). This is normal as not all businesses provide all details on Google Maps. The scraper will extract whatever information is available.

### Export Format Issues
- **Excel**: Requires `openpyxl` package (included in requirements.txt)
- **CSV**: Uses UTF-8 encoding to handle special characters
- **JSON**: Pretty-printed with 2-space indentation for readability

## Alternative: Using Google Places API

For production use or higher reliability, consider using the official Google Places API:
- More reliable and stable
- Higher rate limits
- Requires API key (free tier available)
- Better data structure

## License

This project is for educational purposes. Use responsibly and in accordance with Google's Terms of Service.

