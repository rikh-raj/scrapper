"""
Quick Ambulance Services Scraper - Simplified version
Run this for a quick scrape of ambulance services in India
"""

from scrape_ambulance_india import scrape_ambulance_india, select_cities, INDIAN_CITIES

if __name__ == "__main__":
    print("\n🚑 Quick Ambulance Services Scraper for India")
    print("=" * 70)
    
    # Quick settings - modify these as needed
    MAX_PER_CITY = 25      # Results per city
    MAX_PER_QUERY = 12     # Results per search query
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
    scraper = scrape_ambulance_india(
        max_results_per_city=MAX_PER_CITY,
        max_results_per_query=MAX_PER_QUERY,
        headless=HEADLESS,
        cities=selected_cities
    )
    
    if scraper.businesses:
        # Auto-save to Excel
        filename = "ambulance_services_india.xlsx"
        scraper.save(filename, format="excel")
        print(f"\n✅ Data saved to: {filename}")
        print(f"   Total ambulance services: {len(scraper.businesses)}")
        
        # Show some statistics
        with_contact = sum(1 for b in scraper.businesses if b.get('Contact No', ''))
        with_24hr = sum(1 for b in scraper.businesses if '24' in str(b.get('Hours', '')).lower() or '24' in str(b.get('Name', '')).lower())
        print(f"   Services with contact: {with_contact}")
        print(f"   Services with 24/7 mention: {with_24hr}")
    else:
        print("\n⚠️  No ambulance services found.")
    
    scraper.close()

