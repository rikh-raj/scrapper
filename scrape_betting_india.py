"""
Betting Sites Scraper for India
Scrapes betting sites across major Indian cities

⚠️ LEGAL DISCLAIMER:
- Betting/gambling is illegal in most Indian states (except Goa, Sikkim, Daman)
- This script is for research/educational purposes only
- Ensure compliance with local laws before using this data
- Online fantasy sports (Dream11, MPL) operate in a legal gray area
"""

import time
from google_maps_scraper import GoogleMapsScraper
import pandas as pd

# Major Indian cities to scrape
INDIAN_CITIES = [
    "Mumbai, Maharashtra",
    "Delhi, India",
    "Bangalore, Karnataka",
    "Hyderabad, Telangana",
    "Chennai, Tamil Nadu",
    "Kolkata, West Bengal",
    "Pune, Maharashtra",
    "Ahmedabad, Gujarat",
    "Jaipur, Rajasthan",
    "Surat, Gujarat",
    "Lucknow, Uttar Pradesh",
    "Kanpur, Uttar Pradesh",
    "Nagpur, Maharashtra",
    "Indore, Madhya Pradesh",
    "Thane, Maharashtra",
    "Bhopal, Madhya Pradesh",
    "Visakhapatnam, Andhra Pradesh",
    "Patna, Bihar",
    "Vadodara, Gujarat",
    "Ghaziabad, Uttar Pradesh",
    "Ludhiana, Punjab",
    "Agra, Uttar Pradesh",
    "Nashik, Maharashtra",
    "Faridabad, Haryana",
    "Meerut, Uttar Pradesh",
    "Rajkot, Gujarat",
    "Varanasi, Uttar Pradesh",
    "Srinagar, Jammu and Kashmir",
    "Amritsar, Punjab",
    "Chandigarh, India",
    "Goa, India",  # Legal betting state
    "Sikkim, India",  # Legal betting state
    "Daman, India",  # Legal betting state
]

# Betting-related search queries
BETTING_QUERIES = [
    "betting sites",
    "online betting",
    "sports betting",
    "betting shops",
    "betting centers",
    "fantasy sports",
    "online gambling",
    "betting agents",
]


def select_cities(available_cities):
    """
    Allow user to select which cities to scrape
    
    Args:
        available_cities: List of available cities
        
    Returns:
        List of selected cities
    """
    print("\n" + "=" * 70)
    print("CITY SELECTION")
    print("=" * 70)
    print("\nAvailable cities:")
    for idx, city in enumerate(available_cities, 1):
        print(f"  {idx:2d}. {city}")
    
    print("\nOptions:")
    print("  - Enter city numbers separated by commas (e.g., 1,3,5)")
    print("  - Enter 'all' to select all cities")
    print("  - Enter 'metro' for metro cities only (1-6)")
    print("  - Enter range (e.g., '1-10' for first 10 cities)")
    
    selection = input("\nYour selection: ").strip().lower()
    
    if selection == 'all':
        return available_cities
    elif selection == 'metro':
        return available_cities[:6]  # First 6 are metros
    elif '-' in selection:
        # Handle range like "1-10"
        try:
            start, end = map(int, selection.split('-'))
            return available_cities[start-1:end]
        except:
            print("Invalid range format. Using all cities.")
            return available_cities
    else:
        # Handle comma-separated numbers
        try:
            indices = [int(x.strip()) - 1 for x in selection.split(',')]
            selected = [available_cities[i] for i in indices if 0 <= i < len(available_cities)]
            if selected:
                return selected
            else:
                print("No valid cities selected. Using all cities.")
                return available_cities
        except:
            print("Invalid selection. Using all cities.")
            return available_cities


def scrape_betting_india(max_results_per_city=20, max_results_per_query=10, headless=False, cities=None):
    """
    Scrape betting sites across selected Indian cities
    
    Args:
        max_results_per_city: Maximum results per city (default: 20)
        max_results_per_query: Maximum results per search query (default: 10)
        headless: Run browser in headless mode (default: False)
        cities: List of cities to scrape (None = all cities)
    """
    print("=" * 70)
    print("BETTING SITES SCRAPER FOR INDIA")
    print("=" * 70)
    print("\n⚠️  LEGAL DISCLAIMER:")
    print("   Betting/gambling is illegal in most Indian states.")
    print("   This script is for research/educational purposes only.")
    print("   Ensure compliance with local laws before using this data.\n")
    print("=" * 70)
    
    # Use provided cities or all cities
    cities_to_scrape = cities if cities else INDIAN_CITIES
    
    # Create scraper instance
    scraper = GoogleMapsScraper(headless=headless, max_retries=3)
    
    total_scraped = 0
    all_businesses = []
    
    try:
        for city_idx, city in enumerate(cities_to_scrape, 1):
            print(f"\n{'='*70}")
            print(f"Processing City {city_idx}/{len(INDIAN_CITIES)}: {city}")
            print(f"{'='*70}")
            
            city_businesses = []
            
            for query_idx, query in enumerate(BETTING_QUERIES, 1):
                print(f"\n  Query {query_idx}/{len(BETTING_QUERIES)}: '{query}' in {city}")
                
                try:
                    # Search for this query in this city
                    scraper.businesses = []  # Reset for each query
                    scraper.search_businesses(query, city, max_results_per_query)
                    
                    # Add city information to each business
                    for business in scraper.businesses:
                        if 'City' not in business:
                            business['City'] = city
                        if 'Search Query' not in business:
                            business['Search Query'] = query
                        city_businesses.append(business)
                    
                    print(f"    ✓ Found {len(scraper.businesses)} businesses")
                    total_scraped += len(scraper.businesses)
                    
                    # Be respectful with delays between queries
                    time.sleep(3)
                    
                except Exception as e:
                    print(f"    ✗ Error with query '{query}': {str(e)}")
                    continue
            
            # Remove duplicates within city (same business might appear in multiple queries)
            seen_names = set()
            unique_city_businesses = []
            for business in city_businesses:
                name = business.get('Name', '').strip().lower()
                address = business.get('Address', '').strip().lower()
                key = f"{name}_{address}"
                if key not in seen_names:
                    seen_names.add(key)
                    unique_city_businesses.append(business)
            
            print(f"\n  City Summary: {len(unique_city_businesses)} unique businesses found")
            all_businesses.extend(unique_city_businesses)
            
            # Delay between cities
            if city_idx < len(cities_to_scrape):
                print(f"\n  Waiting 5 seconds before next city...")
                time.sleep(5)
        
        # Update scraper's businesses list with all collected data
        scraper.businesses = all_businesses
        
        # Remove duplicates across all cities
        print(f"\n{'='*70}")
        print("Removing duplicates across all cities...")
        seen_names = set()
        unique_businesses = []
        for business in all_businesses:
            name = business.get('Name', '').strip().lower()
            address = business.get('Address', '').strip().lower()
            website = business.get('Website Link', '').strip().lower()
            
            # Use name + address or name + website as unique key
            if website:
                key = f"{name}_{website}"
            else:
                key = f"{name}_{address}"
            
            if key not in seen_names:
                seen_names.add(key)
                unique_businesses.append(business)
        
        scraper.businesses = unique_businesses
        
        print(f"\n{'='*70}")
        print("SCRAPING COMPLETE!")
        print(f"{'='*70}")
        print(f"Total businesses scraped: {total_scraped}")
        print(f"Unique businesses (after deduplication): {len(unique_businesses)}")
        
        # Statistics by city
        if unique_businesses:
            city_counts = {}
            for business in unique_businesses:
                city = business.get('City', 'Unknown')
                city_counts[city] = city_counts.get(city, 0) + 1
            
            print(f"\nBusinesses by City:")
            for city, count in sorted(city_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  {city}: {count}")
        
        return scraper
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
        scraper.businesses = all_businesses
        return scraper
    except Exception as e:
        print(f"\n\n❌ Error: {str(e)}")
        scraper.businesses = all_businesses
        return scraper


def main():
    """Main function"""
    print("\n" + "=" * 70)
    print("BETTING SITES SCRAPER - ALL INDIA")
    print("=" * 70)
    
    # Get user preferences
    print("\nConfiguration:")
    try:
        max_per_city = int(input("Max results per city (default: 20): ").strip() or "20")
    except ValueError:
        max_per_city = 20
    
    try:
        max_per_query = int(input("Max results per search query (default: 10): ").strip() or "10")
    except ValueError:
        max_per_query = 10
    
    headless_input = input("Run in headless mode? (y/n, default: n): ").strip().lower()
    headless = headless_input == 'y'
    
    # City selection
    print("\n" + "=" * 70)
    print("CITY SELECTION")
    print("=" * 70)
    selected_cities = select_cities(INDIAN_CITIES)
    
    print(f"\nSelected {len(selected_cities)} cities:")
    for city in selected_cities:
        print(f"  - {city}")
    
    print(f"\nThis will scrape {len(selected_cities)} cities with {len(BETTING_QUERIES)} queries each.")
    estimated_minutes = len(selected_cities) * len(BETTING_QUERIES) * 30 / 60
    print(f"Estimated time: ~{estimated_minutes:.1f} minutes")
    confirm = input("\nContinue? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("Cancelled.")
        return
    
    # Run scraper
    scraper = scrape_betting_india(
        max_results_per_city=max_per_city,
        max_results_per_query=max_per_query,
        headless=headless,
        cities=selected_cities
    )
    
    if not scraper.businesses:
        print("\nNo businesses found. Exiting.")
        scraper.close()
        return
    
    # Save results
    print(f"\n{'='*70}")
    print("Choose export format:")
    print("1. Excel (.xlsx)")
    print("2. CSV (.csv)")
    print("3. JSON (.json)")
    format_choice = input("Enter choice (1-3, default: 1): ").strip() or "1"
    
    default_filename = "betting_sites_india"
    if format_choice == "2":
        default_filename = "betting_sites_india.csv"
        format_type = "csv"
    elif format_choice == "3":
        default_filename = "betting_sites_india.json"
        format_type = "json"
    else:
        default_filename = "betting_sites_india.xlsx"
        format_type = "excel"
    
    filename = input(f"\nEnter filename (default: '{default_filename}'): ").strip() or default_filename
    scraper.save(filename, format=format_type)
    
    # Final summary
    print(f"\n{'='*70}")
    print("FINAL SUMMARY")
    print(f"{'='*70}")
    print(f"Total unique businesses: {len(scraper.businesses)}")
    if scraper.businesses:
        with_website = sum(1 for b in scraper.businesses if b.get('Website') == 'Yes')
        with_rating = sum(1 for b in scraper.businesses if b.get('Rating', ''))
        with_contact = sum(1 for b in scraper.businesses if b.get('Contact No', ''))
        
        print(f"Businesses with website: {with_website}")
        print(f"Businesses with rating: {with_rating}")
        print(f"Businesses with contact: {with_contact}")
        print(f"\nData saved to: {filename}")
    
    scraper.close()


if __name__ == "__main__":
    main()

