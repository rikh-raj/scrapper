"""
Quick Betting Sites Scraper - Simplified version
Run this for a quick scrape of betting sites in India
"""

from scrape_betting_india import scrape_betting_india, select_cities, INDIAN_CITIES

if __name__ == "__main__":
    print("\n🚀 Quick Betting Sites Scraper for India")
    print("=" * 70)
    
    # Quick settings - modify these as needed
    MAX_PER_CITY = 15      # Results per city
    MAX_PER_QUERY = 8      # Results per search query
    HEADLESS = False       # Set to True to run in background
    
    print(f"\nSettings:")
    print(f"  - Max per city: {MAX_PER_CITY}")
    print(f"  - Max per query: {MAX_PER_QUERY}")
    print(f"  - Headless mode: {HEADLESS}")
    
    # City selection
    selected_cities = select_cities(INDIAN_CITIES)
    
    print(f"\nSelected {len(selected_cities)} cities to scrape.")
    print("Press Ctrl+C to stop at any time.\n")
    
    # Run the scraper
    scraper = scrape_betting_india(
        max_results_per_city=MAX_PER_CITY,
        max_results_per_query=MAX_PER_QUERY,
        headless=HEADLESS,
        cities=selected_cities
    )
    
    if scraper.businesses:
        # Auto-save to Excel
        filename = "betting_sites_india.xlsx"
        scraper.save(filename, format="excel")
        print(f"\n✅ Data saved to: {filename}")
        print(f"   Total businesses: {len(scraper.businesses)}")
    else:
        print("\n⚠️  No businesses found.")
    
    scraper.close()

