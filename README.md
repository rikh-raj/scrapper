# Google Maps Business Scraper

A comprehensive Python web scraping tool that extracts local business information from Google Maps and exports it to Excel, CSV, or JSON format. Includes specialized scrapers for specific use cases like betting sites and ambulance services across India.

## Features

### Core Scraper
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
- Automatic retry mechanism for failed scrapes (configurable, default: 3 retries)
- Improved error handling and logging
- Efficient link extraction
- Automatic deduplication

### Specialized Scrapers
- **Betting Sites Scraper**: Scrapes betting sites across major Indian cities
- **Ambulance Services Scraper**: Scrapes ambulance and emergency medical services across India
- **City Selection**: Choose specific cities to scrape (all, metro only, custom selection, or range)
- **Multiple Search Queries**: Uses multiple related search terms per city for comprehensive coverage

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

### Basic Scraper

#### Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the scraper:**
```bash
python google_maps_scraper.py
```

#### Interactive Mode

The script will prompt you for:
- **Business type or search query**: e.g., "restaurants", "dentists", "coffee shops"
- **Location**: e.g., "New York, NY", "London, UK", "Los Angeles, CA"
- **Maximum number of businesses**: How many businesses to scrape (default: 20)
- **Headless mode**: Run browser in background (y/n, default: n)
- **Export format**: Choose Excel (1), CSV (2), or JSON (3)
- **Filename**: Name for the output file

#### Example Run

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

### Specialized Scrapers

#### Betting Sites Scraper (India)

Scrapes betting sites across major Indian cities with multiple search queries.

**⚠️ Legal Disclaimer**: Betting/gambling is illegal in most Indian states (except Goa, Sikkim, Daman). This script is for research/educational purposes only.

**Run the full interactive version:**
```bash
python scrape_betting_india.py
```

**Quick run (pre-configured):**
```bash
python quick_betting_scrape.py
```

**Features:**
- 33 major Indian cities
- 8 betting-related search queries per city
- City selection menu
- Automatic deduplication
- Tracks City and Search Query fields

**City Selection Options:**
- Enter specific city numbers: `1,3,5,7`
- Enter `all` for all cities
- Enter `metro` for metro cities only (Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Kolkata)
- Enter range: `1-10` for first 10 cities

#### Ambulance Services Scraper (India)

Scrapes ambulance and emergency medical services across major Indian cities.

**Run the full interactive version:**
```bash
python scrape_ambulance_india.py
```

**Quick run (pre-configured):**
```bash
python quick_ambulance_scrape.py
```

**Features:**
- 44 major Indian cities
- 12 ambulance-related search queries per city
- City selection menu
- Special tracking for 24/7 services
- Automatic deduplication
- Tracks City and Search Query fields

**Search Queries Include:**
- ambulance services
- emergency ambulance
- 24 hour ambulance
- medical ambulance
- emergency medical services
- ambulance transport
- ambulance booking
- air ambulance
- and more...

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

### Using Specialized Scrapers Programmatically

```python
from scrape_ambulance_india import scrape_ambulance_india, INDIAN_CITIES

# Scrape specific cities
selected_cities = ["Mumbai, Maharashtra", "Delhi, India", "Bangalore, Karnataka"]
scraper = scrape_ambulance_india(
    max_results_per_city=30,
    max_results_per_query=15,
    headless=False,
    cities=selected_cities
)

# Save results
scraper.save("ambulance_services.xlsx", format="excel")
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
| **City** | City name (for specialized scrapers) |
| **Search Query** | Search query used (for specialized scrapers) |

**Note:** Not all businesses will have complete information. Empty fields are left blank.

## File Structure

```
google_maps_scraper/
├── google_maps_scraper.py      # Main scraper class
├── scrape_betting_india.py     # Betting sites scraper for India
├── scrape_ambulance_india.py   # Ambulance services scraper for India
├── quick_betting_scrape.py     # Quick betting scraper
├── quick_ambulance_scrape.py   # Quick ambulance scraper
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Important Notes

1. **Rate Limiting**: The scraper includes delays between requests to be respectful to Google's servers. Scraping too aggressively may result in IP blocking.

2. **Retry Mechanism**: The scraper automatically retries failed scrapes up to 3 times (configurable). This helps handle temporary network issues or page load problems.

3. **Google Maps Changes**: Google Maps frequently updates its interface. If the scraper stops working, the selectors may need to be updated.

4. **Legal Considerations**: 
   - Make sure you comply with Google's Terms of Service
   - Consider using the official Google Places API for production use
   - This tool is for educational purposes
   - **Betting Scraper**: Betting/gambling is illegal in most Indian states. Use responsibly and for research purposes only.

5. **ChromeDriver**: The script automatically downloads the appropriate ChromeDriver using `webdriver-manager`. Make sure Chrome browser is installed.

6. **Headless Mode**: Running in headless mode is faster but may be more easily detected. Use regular mode for more reliable results.

7. **Export Formats**: 
   - **Excel**: Best for viewing in spreadsheet applications
   - **CSV**: Universal format, easy to import into databases
   - **JSON**: Best for programmatic use and data processing

8. **City Selection**: When using specialized scrapers, you can select specific cities to save time and focus on areas of interest.

## Troubleshooting

### ChromeDriver Issues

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
- Some queries may not return results in certain locations

### Missing Data
Some businesses may not have complete information (website, phone number, rating, etc.). This is normal as not all businesses provide all details on Google Maps. The scraper will extract whatever information is available.

### Export Format Issues
- **Excel**: Requires `openpyxl` package (included in requirements.txt)
- **CSV**: Uses UTF-8 encoding to handle special characters
- **JSON**: Pretty-printed with 2-space indentation for readability

### Specialized Scraper Issues
- **Long Runtime**: Scraping multiple cities can take hours. Use city selection to limit scope.
- **Interrupted Scraping**: Press Ctrl+C to stop. The script will save what it has collected so far.
- **Memory Usage**: Large scrapes may use significant memory. Consider processing in batches.

## Performance Tips

1. **Use City Selection**: Instead of scraping all cities, select only the ones you need
2. **Adjust Limits**: Reduce `max_results_per_city` and `max_results_per_query` for faster scraping
3. **Headless Mode**: Use headless mode for faster execution (but may be less reliable)
4. **Batch Processing**: For very large scrapes, consider running multiple smaller batches
5. **Deduplication**: The script automatically removes duplicates, but you can review the logic if needed

## Examples

### Example 1: Scrape Restaurants in a Single City
```bash
python google_maps_scraper.py
# Enter: restaurants
# Enter: Mumbai, Maharashtra
# Enter: 50
```

### Example 2: Scrape Ambulance Services in Metro Cities Only
```bash
python scrape_ambulance_india.py
# When prompted for cities, enter: metro
```

### Example 3: Scrape Betting Sites in Specific Cities
```bash
python scrape_betting_india.py
# When prompted for cities, enter: 1,2,3,48,49,50
# (Selects Mumbai, Delhi, Bangalore, Goa, Sikkim, Daman)
```

## Alternative: Using Google Places API

For production use or higher reliability, consider using the official Google Places API:
- More reliable and stable
- Higher rate limits
- Requires API key (free tier available)
- Better data structure
- Official support and documentation

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is for educational purposes. Use responsibly and in accordance with Google's Terms of Service.

## Changelog

### Version 2.0
- Added specialized scrapers (betting sites, ambulance services)
- Added city selection functionality
- Added multiple search queries per city
- Improved deduplication logic
- Enhanced error handling and logging
- Added retry mechanism
- Multiple export formats (Excel, CSV, JSON)
- Expanded data fields (rating, reviews, hours, coordinates, etc.)

### Version 1.0
- Basic Google Maps scraping functionality
- Excel export only
- Basic data fields
