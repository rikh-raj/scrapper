"""
Google Maps Business Scraper
Scrapes local businesses from Google Maps and exports to Excel, CSV, or JSON
"""

import time
import re
import json
import logging
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from typing import List, Dict, Optional

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class GoogleMapsScraper:
    def __init__(self, headless: bool = False, max_retries: int = 3):
        """
        Initialize the Google Maps scraper
        
        Args:
            headless: Run browser in headless mode (default: False)
            max_retries: Maximum number of retries for failed scrapes (default: 3)
        """
        self.headless = headless
        self.driver = None
        self.businesses = []
        self.max_retries = max_retries
        
    def setup_driver(self):
        """Setup Chrome WebDriver"""
        options = webdriver.ChromeOptions()
        if self.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            # Try to get ChromeDriver path from webdriver-manager
            driver_path = ChromeDriverManager().install()
            
            # Fix for macOS ARM: webdriver-manager sometimes points to wrong file
            # Check if the path exists and is executable
            if os.path.exists(driver_path):
                # If it's a directory or wrong file, look for the actual chromedriver
                if os.path.isdir(driver_path) or not os.access(driver_path, os.X_OK):
                    # Look for chromedriver in the parent directory or subdirectories
                    parent_dir = Path(driver_path).parent
                    possible_paths = [
                        parent_dir / "chromedriver",
                        parent_dir / "chromedriver-mac-arm64" / "chromedriver",
                        parent_dir / "chromedriver-mac-x64" / "chromedriver",
                    ]
                    
                    for path in possible_paths:
                        if path.exists():
                            # Make sure it's executable
                            os.chmod(str(path), 0o755)
                            if os.access(str(path), os.X_OK):
                                driver_path = str(path)
                                break
                    else:
                        # Search recursively for chromedriver executable
                        for root, dirs, files in os.walk(str(parent_dir)):
                            for file in files:
                                if file == "chromedriver" and not file.endswith('.zip'):
                                    full_path = os.path.join(root, file)
                                    # Make sure it's executable
                                    try:
                                        os.chmod(full_path, 0o755)
                                    except:
                                        pass
                                    if os.access(full_path, os.X_OK):
                                        driver_path = full_path
                                        break
                            if driver_path != ChromeDriverManager().install():
                                break
            
            service = Service(driver_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.maximize_window()
            
        except Exception as e:
            logger.error(f"Error setting up ChromeDriver: {str(e)}")
            logger.info("Trying alternative method...")
            # Fallback: try without specifying service (let Selenium find it)
            try:
                self.driver = webdriver.Chrome(options=options)
                self.driver.maximize_window()
            except Exception as e2:
                logger.error(f"Failed to setup ChromeDriver: {str(e2)}")
                raise Exception("Could not initialize ChromeDriver. Please ensure Chrome browser is installed and up to date.")
        
    def search_businesses(self, query: str, location: str, max_results: int = 20):
        """
        Search for businesses on Google Maps
        
        Args:
            query: Business type or search query (e.g., "restaurants", "dentists")
            location: Location to search (e.g., "New York, NY", "London, UK")
            max_results: Maximum number of businesses to scrape
        """
        if not self.driver:
            self.setup_driver()
            
        try:
            # Navigate to Google Maps
            search_query = f"{query} in {location}"
            url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
            self.driver.get(url)
            time.sleep(3)
            
            # Wait for results to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[role='article']"))
                )
            except TimeoutException:
                logger.error("No results found or page didn't load properly")
                return
            
            # Scroll to load more results
            self._scroll_results(max_results)
            
            # Extract business links
            business_links = self._get_business_links(max_results)
            
            logger.info(f"Found {len(business_links)} businesses. Starting to scrape details...")
            
            # Scrape each business with retry mechanism
            for idx, link in enumerate(business_links, 1):
                if idx > max_results:
                    break
                    
                logger.info(f"Scraping business {idx}/{len(business_links)}...")
                business_data = self._scrape_with_retry(link)
                if business_data and self._validate_business_data(business_data):
                    self.businesses.append(business_data)
                time.sleep(2)  # Be respectful with delays
                
        except Exception as e:
            logger.error(f"Error during search: {str(e)}")
            
    def _scroll_results(self, max_results: int):
        """Scroll the results panel to load more businesses"""
        try:
            results_panel = self.driver.find_element(By.CSS_SELECTOR, "[role='feed']")
            
            scrolls = max(1, max_results // 10)  # Scroll more for more results
            for i in range(scrolls):
                self.driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight", 
                    results_panel
                )
                time.sleep(2)
        except:
            # If scrolling fails, try alternative method
            for i in range(max_results // 5):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
            
    def _get_business_links(self, max_results: int) -> List[str]:
        """Extract links to individual business pages - improved method"""
        links = []
        try:
            # Find all business result elements
            results = self.driver.find_elements(By.CSS_SELECTOR, "[role='article']")
            
            for result in results[:max_results]:
                try:
                    # Try to extract link directly from href attribute first
                    link_elements = result.find_elements(By.CSS_SELECTOR, "a[href*='/place/'], a[href*='/data=']")
                    if link_elements:
                        href = link_elements[0].get_attribute('href')
                        if href and ('/place/' in href or '/data=' in href):
                            links.append(href)
                            continue
                    
                    # Fallback: Click to get the business link
                    result.click()
                    time.sleep(1.5)
                    
                    # Get current URL which contains the business ID
                    current_url = self.driver.current_url
                    if '/place/' in current_url or '/data=' in current_url:
                        links.append(current_url)
                        
                except Exception as e:
                    logger.debug(f"Error extracting link for result: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error getting business links: {str(e)}")
            
        return list(set(links))  # Remove duplicates
    
    def _scrape_with_retry(self, url: str) -> Optional[Dict]:
        """Scrape business details with retry mechanism"""
        for attempt in range(self.max_retries):
            try:
                business_data = self._scrape_business_details(url)
                if business_data:
                    return business_data
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries} failed for {url}: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(2)  # Wait before retry
        return None
    
    def _validate_business_data(self, business_data: Dict) -> bool:
        """Validate that business data has at least a name"""
        return bool(business_data.get('Name', '').strip())
    
    def _scrape_business_details(self, url: str) -> Dict:
        """Scrape details from a business page"""
        try:
            self.driver.get(url)
            time.sleep(3)
            
            business_data = {
                'Name': '',
                'Business Type': '',
                'Rating': '',
                'Number of Reviews': '',
                'Website': 'No',
                'Website Link': '',
                'Address': '',
                'Contact No': '',
                'Hours': '',
                'Price Range': '',
                'Description': '',
                'Latitude': '',
                'Longitude': ''
            }
            
            # Extract name
            try:
                name_element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h1[data-attrid='title']"))
                )
                business_data['Name'] = name_element.text.strip()
            except:
                try:
                    name_element = self.driver.find_element(By.CSS_SELECTOR, "h1")
                    business_data['Name'] = name_element.text.strip()
                except:
                    pass
            
            # Extract business type/category
            try:
                category_elements = self.driver.find_elements(By.CSS_SELECTOR, "[jsaction*='category']")
                if category_elements:
                    business_data['Business Type'] = category_elements[0].text.strip()
                else:
                    # Try alternative selectors
                    category_elements = self.driver.find_elements(By.CSS_SELECTOR, "button[data-value*='Category']")
                    if category_elements:
                        business_data['Business Type'] = category_elements[0].get_attribute('data-value')
                    else:
                        # Try another selector
                        category_elements = self.driver.find_elements(By.CSS_SELECTOR, "[aria-label*='Category']")
                        if category_elements:
                            business_data['Business Type'] = category_elements[0].get_attribute('aria-label')
            except Exception as e:
                logger.debug(f"Error extracting business type: {str(e)}")
            
            # Extract rating and number of reviews
            try:
                # Try to find rating element
                rating_elements = self.driver.find_elements(By.CSS_SELECTOR, "[aria-label*='stars'], [aria-label*='rating']")
                for elem in rating_elements:
                    aria_label = elem.get_attribute('aria-label')
                    if aria_label:
                        # Extract rating (e.g., "4.5 stars" -> "4.5")
                        rating_match = re.search(r'(\d+\.?\d*)', aria_label)
                        if rating_match:
                            business_data['Rating'] = rating_match.group(1)
                            # Extract number of reviews
                            reviews_match = re.search(r'(\d+[\d,]*)\s*(?:reviews?|ratings?)', aria_label, re.IGNORECASE)
                            if reviews_match:
                                business_data['Number of Reviews'] = reviews_match.group(1).replace(',', '')
                            break
                
                # Alternative method: look for rating in text
                if not business_data['Rating']:
                    rating_text = self.driver.find_elements(By.CSS_SELECTOR, "span[aria-label*='stars']")
                    if rating_text:
                        for span in rating_text:
                            text = span.get_attribute('aria-label') or span.text
                            rating_match = re.search(r'(\d+\.?\d*)', text)
                            if rating_match:
                                business_data['Rating'] = rating_match.group(1)
                                break
                
                # Extract number of reviews separately if not found
                if not business_data['Number of Reviews']:
                    reviews_elements = self.driver.find_elements(By.CSS_SELECTOR, "span[aria-label*='review'], button[aria-label*='review']")
                    for elem in reviews_elements:
                        text = elem.get_attribute('aria-label') or elem.text
                        reviews_match = re.search(r'(\d+[\d,]*)\s*(?:reviews?|ratings?)', text, re.IGNORECASE)
                        if reviews_match:
                            business_data['Number of Reviews'] = reviews_match.group(1).replace(',', '')
                            break
            except Exception as e:
                logger.debug(f"Error extracting rating/reviews: {str(e)}")
            
            # Extract address
            try:
                address_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']")
                address_button.click()
                time.sleep(1)
                address_element = self.driver.find_element(By.CSS_SELECTOR, "[data-item-id='address']")
                business_data['Address'] = address_element.text.strip()
            except:
                try:
                    # Alternative method
                    address_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id='address']")
                    if address_elements:
                        business_data['Address'] = address_elements[0].text.strip()
                except:
                    pass
            
            # Extract contact number
            try:
                phone_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='phone']")
                phone_text = phone_button.text.strip()
                # Extract phone number using regex
                phone_match = re.search(r'[\d\s\-\+\(\)]+', phone_text)
                if phone_match:
                    business_data['Contact No'] = phone_match.group().strip()
            except:
                try:
                    # Alternative method
                    phone_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='phone']")
                    if phone_elements:
                        phone_text = phone_elements[0].text.strip()
                        phone_match = re.search(r'[\d\s\-\+\(\)]+', phone_text)
                        if phone_match:
                            business_data['Contact No'] = phone_match.group().strip()
                except:
                    pass
            
            # Extract website
            try:
                website_button = self.driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']")
                website_link = website_button.get_attribute('href')
                if website_link and 'http' in website_link:
                    business_data['Website'] = 'Yes'
                    business_data['Website Link'] = website_link
            except:
                try:
                    # Alternative method - look for website in the info panel
                    website_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href^='http']")
                    for elem in website_elements:
                        href = elem.get_attribute('href')
                        if href and 'maps.google.com' not in href and 'google.com' not in href:
                            business_data['Website'] = 'Yes'
                            business_data['Website Link'] = href
                            break
                except Exception as e:
                    logger.debug(f"Error extracting website: {str(e)}")
            
            # Extract hours of operation
            try:
                hours_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='hours'], button[data-item-id*='opening']")
                hours_text = hours_button.text.strip()
                if hours_text and ('open' in hours_text.lower() or 'closed' in hours_text.lower() or 'hours' in hours_text.lower()):
                    business_data['Hours'] = hours_text
                else:
                    # Try clicking to get full hours
                    hours_button.click()
                    time.sleep(1)
                    hours_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='hours']")
                    if hours_elements:
                        business_data['Hours'] = hours_elements[0].text.strip()
            except:
                try:
                    # Alternative method
                    hours_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='hours'], [aria-label*='hours']")
                    if hours_elements:
                        business_data['Hours'] = hours_elements[0].text.strip()
                except Exception as e:
                    logger.debug(f"Error extracting hours: {str(e)}")
            
            # Extract price range
            try:
                price_elements = self.driver.find_elements(By.CSS_SELECTOR, "span[aria-label*='price'], button[aria-label*='price']")
                for elem in price_elements:
                    text = elem.get_attribute('aria-label') or elem.text
                    if '$' in text:
                        # Extract price range (e.g., "$$" or "$ - $$")
                        price_match = re.search(r'(\$+\s*\-?\s*\$*)', text)
                        if price_match:
                            business_data['Price Range'] = price_match.group(1).strip()
                            break
            except Exception as e:
                logger.debug(f"Error extracting price range: {str(e)}")
            
            # Extract description/about
            try:
                # Look for "About" section
                about_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-section-id='overview'], [aria-label*='About']")
                for elem in about_elements:
                    text = elem.text.strip()
                    if text and len(text) > 20:  # Only if substantial text
                        business_data['Description'] = text[:500]  # Limit to 500 chars
                        break
            except Exception as e:
                logger.debug(f"Error extracting description: {str(e)}")
            
            # Extract coordinates from URL or page
            try:
                current_url = self.driver.current_url
                # Try to extract coordinates from URL
                coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', current_url)
                if coord_match:
                    business_data['Latitude'] = coord_match.group(1)
                    business_data['Longitude'] = coord_match.group(2)
                else:
                    # Try to get from page source or data attributes
                    coord_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-lat], [data-lng]")
                    if coord_elements:
                        lat = coord_elements[0].get_attribute('data-lat')
                        lng = coord_elements[0].get_attribute('data-lng')
                        if lat and lng:
                            business_data['Latitude'] = lat
                            business_data['Longitude'] = lng
            except Exception as e:
                logger.debug(f"Error extracting coordinates: {str(e)}")
            
            # If name is still empty, try to get it from URL or page title
            if not business_data['Name']:
                try:
                    title = self.driver.title
                    business_data['Name'] = title.split(' - ')[0] if ' - ' in title else title
                except:
                    pass
            
            return business_data if business_data['Name'] else None
            
        except Exception as e:
            logger.error(f"Error scraping business details: {str(e)}")
            return None
    
    def save_to_excel(self, filename: str = 'businesses.xlsx'):
        """Save scraped businesses to Excel file"""
        if not self.businesses:
            logger.warning("No businesses to save!")
            return
            
        df = pd.DataFrame(self.businesses)
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'
        df.to_excel(filename, index=False, engine='openpyxl')
        logger.info(f"Successfully saved {len(self.businesses)} businesses to {filename}")
    
    def save_to_csv(self, filename: str = 'businesses.csv'):
        """Save scraped businesses to CSV file"""
        if not self.businesses:
            logger.warning("No businesses to save!")
            return
            
        df = pd.DataFrame(self.businesses)
        if not filename.endswith('.csv'):
            filename += '.csv'
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"Successfully saved {len(self.businesses)} businesses to {filename}")
    
    def save_to_json(self, filename: str = 'businesses.json'):
        """Save scraped businesses to JSON file"""
        if not self.businesses:
            logger.warning("No businesses to save!")
            return
            
        if not filename.endswith('.json'):
            filename += '.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.businesses, f, indent=2, ensure_ascii=False)
        logger.info(f"Successfully saved {len(self.businesses)} businesses to {filename}")
    
    def save(self, filename: str, format: str = 'auto'):
        """
        Save scraped businesses to file (auto-detect format or specify)
        
        Args:
            filename: Output filename
            format: 'excel', 'csv', 'json', or 'auto' (detect from extension)
        """
        if not self.businesses:
            logger.warning("No businesses to save!")
            return
        
        if format == 'auto':
            if filename.endswith('.csv'):
                self.save_to_csv(filename)
            elif filename.endswith('.json'):
                self.save_to_json(filename)
            else:
                self.save_to_excel(filename)
        elif format.lower() == 'csv':
            self.save_to_csv(filename)
        elif format.lower() == 'json':
            self.save_to_json(filename)
        else:
            self.save_to_excel(filename)
        
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()


def main():
    """Main function to run the scraper"""
    print("Google Maps Business Scraper")
    print("=" * 40)
    
    # Get user input
    query = input("Enter business type or search query (e.g., 'restaurants', 'dentists'): ").strip()
    if not query:
        query = "restaurants"
        print(f"Using default: {query}")
    
    location = input("Enter location (e.g., 'New York, NY'): ").strip()
    if not location:
        location = "New York, NY"
        print(f"Using default: {location}")
    
    try:
        max_results = int(input("Enter maximum number of businesses to scrape (default: 20): ").strip() or "20")
    except ValueError:
        max_results = 20
    
    headless_input = input("Run in headless mode? (y/n, default: n): ").strip().lower()
    headless = headless_input == 'y'
    
    # Create scraper instance
    scraper = GoogleMapsScraper(headless=headless)
    
    try:
        # Search and scrape
        scraper.search_businesses(query, location, max_results)
        
        # Save to file
        print("\nChoose export format:")
        print("1. Excel (.xlsx)")
        print("2. CSV (.csv)")
        print("3. JSON (.json)")
        format_choice = input("Enter choice (1-3, default: 1): ").strip() or "1"
        
        default_filename = "businesses"
        if format_choice == "2":
            default_filename = "businesses.csv"
            format_type = "csv"
        elif format_choice == "3":
            default_filename = "businesses.json"
            format_type = "json"
        else:
            default_filename = "businesses.xlsx"
            format_type = "excel"
        
        filename = input(f"\nEnter filename (default: '{default_filename}'): ").strip() or default_filename
        scraper.save(filename, format=format_type)
        
        # Print summary
        print(f"\n{'='*50}")
        print("Summary:")
        print(f"{'='*50}")
        print(f"Total businesses scraped: {len(scraper.businesses)}")
        if scraper.businesses:
            with_website = sum(1 for b in scraper.businesses if b['Website'] == 'Yes')
            with_rating = sum(1 for b in scraper.businesses if b.get('Rating', ''))
            with_hours = sum(1 for b in scraper.businesses if b.get('Hours', ''))
            print(f"Businesses with website: {with_website}")
            print(f"Businesses with rating: {with_rating}")
            print(f"Businesses with hours: {with_hours}")
            print(f"Businesses without website: {len(scraper.businesses) - with_website}")
        
    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user")
    except Exception as e:
        print(f"\nError: {str(e)}")
    finally:
        scraper.close()


if __name__ == "__main__":
    main()

