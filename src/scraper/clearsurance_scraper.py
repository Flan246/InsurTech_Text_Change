"""Clearsurance scraper for insurance company reviews (Selenium-enabled for dynamic content)"""
import sys
from pathlib import Path
import re
from typing import List, Optional
from datetime import datetime
from bs4 import BeautifulSoup
import time
import requests

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.scraper.base_scraper import BaseScraper, ReviewData
from src.scraper.utils import get_random_user_agent, create_selenium_driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class ClearsuranceScraper(BaseScraper):
    """Scraper for Clearsurance insurance reviews"""
    
    BASE_URL = 'https://clearsurance.com'
    
    # Known company URL mappings (Clearsurance uses custom URL slugs)
    # Updated with actual URLs from Clearsurance website
    COMPANY_URLS = {
        'lemonade': '/insurance-company/lemonade-insurance-company-5851ea2d0b01ce3345a66f23',
        'root': '/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f',  # Updated with actual URL
        'metromile': '/insurance-company/metromile-58f0fb3814d666658ca3344d',  # Updated with actual URL
        'hippo': '/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb',  # Updated with actual URL
        'progressive': '/insurance-company/progressive-insurance',
        'geico': '/insurance-company/geico-insurance',
        'state farm': '/insurance-company/state-farm-insurance',
        'allstate': '/insurance-company/allstate-insurance',
        'liberty mutual': '/insurance-company/liberty-mutual-insurance',
        'farmers insurance': '/insurance-company/farmers-insurance',
        'next insurance': '/insurance-company/next-insurance',  # Added
    }
    
    def __init__(self, config: dict, use_selenium: bool = True):
        """
        Initialize Clearsurance scraper
        
        Args:
            config: Configuration dictionary
            use_selenium: Whether to use Selenium for dynamic content (default: True)
        """
        super().__init__(config)
        self.use_selenium = use_selenium
        self.driver = None
        
        # Keep requests session as fallback
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://clearsurance.com',
            'Connection': 'keep-alive',
        })
    
    def __del__(self):
        """Clean up Selenium driver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    def get_company_url(self, company: str) -> str:
        """
        Get Clearsurance URL for a company
        
        Args:
            company: Company name
            
        Returns:
            Full URL to company reviews page
        """
        company_lower = company.lower()
        
        # Try exact match first
        if company_lower in self.COMPANY_URLS:
            return f"{self.BASE_URL}{self.COMPANY_URLS[company_lower]}"
        
        # Try partial match
        for key, url in self.COMPANY_URLS.items():
            if key in company_lower or company_lower in key:
                return f"{self.BASE_URL}{url}"
        
        # Fallback: construct generic URL
        slug = company_lower.replace(' ', '-').replace('insurance', '').strip('-')
        return f"{self.BASE_URL}/insurance-company/{slug}-insurance"
    
    def scrape(self, company: str, max_reviews: int = 100,
               claim_only: bool = True) -> List[ReviewData]:
        """
        Scrape reviews from Clearsurance using Selenium for dynamic content
        
        Args:
            company: Company name
            max_reviews: Maximum number of reviews to collect
            claim_only: Filter for claim-related reviews only
            
        Returns:
            List of ReviewData objects
        """
        print(f"\nScraping Clearsurance for {company}...")
        
        company_url = self.get_company_url(company)
        reviews_url = f"{company_url}#reviews"
        
        print(f"  URL: {reviews_url}")
        print(f"  Using Selenium: {self.use_selenium}")
        
        if self.use_selenium:
            return self._scrape_with_selenium(reviews_url, company, max_reviews, claim_only)
        else:
            return self._scrape_with_requests(reviews_url, company, max_reviews, claim_only)
    
    def _scrape_with_selenium(self, url: str, company: str, 
                             max_reviews: int, claim_only: bool) -> List[ReviewData]:
        """Scrape using Selenium for dynamic content, fallback to requests if fails"""
        try:
            # Create Selenium driver
            print("  Initializing Selenium driver...")
            try:
                self.driver = create_selenium_driver(headless=True)
            except Exception as e:
                print(f"  ⚠ Selenium driver creation failed: {e}")
                print(f"  ↳ Falling back to requests (static HTML only)...")
                return self._scrape_with_requests(url, company, max_reviews, claim_only)
            self.driver.get(url)
            
            # Wait for page to load
            print("  Waiting for page to load...")
            time.sleep(3)  # Initial page load
            
            # Scroll to reviews section
            try:
                # Try to find and click on reviews tab/section
                reviews_section = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.ID, "reviews"))
                )
                self.driver.execute_script("arguments[0].scrollIntoView(true);", reviews_section)
                time.sleep(2)
            except TimeoutException:
                print("  ⚠ Reviews section not found, continuing...")
            
            # Load more reviews by scrolling
            print("  Loading reviews by scrolling...")
            reviews_collected = []
            last_count = 0
            scroll_attempts = 0
            max_scrolls = 20  # Maximum scroll attempts
            
            while len(reviews_collected) < max_reviews and scroll_attempts < max_scrolls:
                # Scroll down to load more
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)  # Wait for content to load
                
                # Try clicking "Load More" button if it exists
                try:
                    load_more_buttons = self.driver.find_elements(
                        By.XPATH, 
                        "//button[contains(text(), 'Load More') or contains(text(), 'Show More') or contains(text(), 'More Reviews')]"
                    )
                    for button in load_more_buttons:
                        if button.is_displayed():
                            self.driver.execute_script("arguments[0].click();", button)
                            time.sleep(2)
                            break
                except:
                    pass
                
                # Parse current page
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                review_elements = self._find_review_elements(soup)
                
                # Parse new reviews
                for idx, element in enumerate(review_elements):
                    if len(reviews_collected) >= max_reviews:
                        break
                    
                    # Skip if we've already parsed this review
                    review = self._parse_review_element(element, company, len(reviews_collected))
                    
                    if review and review.review_id not in [r.review_id for r in reviews_collected]:
                        if claim_only and not review.claim_related:
                            continue
                        
                        reviews_collected.append(review)
                        self.reviews.append(review)
                
                # Check if we got new reviews
                if len(reviews_collected) == last_count:
                    scroll_attempts += 1
                    if scroll_attempts >= 3:
                        print(f"  No new reviews after {scroll_attempts} scrolls, stopping...")
                        break
                else:
                    scroll_attempts = 0
                    print(f"  Loaded {len(reviews_collected)} reviews so far...")
                
                last_count = len(reviews_collected)
            
            print(f"  ✓ Collected {len(reviews_collected)} reviews")
            
            # Clean up
            if self.driver:
                self.driver.quit()
                self.driver = None
            
            return reviews_collected
            
        except Exception as e:
            print(f"  ✗ Error scraping with Selenium: {e}")
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
                self.driver = None
            
            # Fallback to requests if Selenium fails
            print(f"  ↳ Falling back to requests (static HTML only)...")
            return self._scrape_with_requests(url, company, max_reviews, claim_only)
    
    def _scrape_with_requests(self, url: str, company: str,
                              max_reviews: int, claim_only: bool) -> List[ReviewData]:
        """Fallback: Scrape using requests (limited to initial page load)"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            review_elements = self._find_review_elements(soup)
            
            if not review_elements:
                print(f"  ⚠ No reviews found (may need Selenium for dynamic content)")
                return []
            
            print(f"  Found {len(review_elements)} reviews on page")
            
            reviews_collected = []
            for idx, element in enumerate(review_elements):
                if len(reviews_collected) >= max_reviews:
                    break
                
                review = self._parse_review_element(element, company, idx)
                
                if review:
                    if claim_only and not review.claim_related:
                        continue
                    
                    reviews_collected.append(review)
                    self.reviews.append(review)
            
            print(f"  ✓ Collected {len(reviews_collected)} reviews")
            return reviews_collected
            
        except Exception as e:
            print(f"  ✗ Error scraping: {e}")
            return []
    
    def _find_review_elements(self, soup: BeautifulSoup) -> List:
        """
        Find review elements on the page
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of review elements
        """
        # Try multiple selector strategies
        
        # Strategy 1: Look for review containers with specific classes
        reviews = soup.find_all('div', {'class': re.compile(r'review|Review', re.I)})
        
        if reviews:
            # Filter to likely review containers (those with rating and text)
            valid_reviews = []
            for review in reviews:
                has_rating = review.find('span', {'class': re.compile(r'star|rating', re.I)})
                has_text = bool(review.find('p') or review.find('div'))
                if has_rating or has_text:
                    valid_reviews.append(review)
            
            if valid_reviews:
                return valid_reviews
        
        # Strategy 2: Look for article elements
        reviews = soup.find_all('article')
        if reviews:
            return reviews
        
        # Strategy 3: Look for divs with data attributes
        reviews = soup.find_all('div', {'data-review-id': True})
        if reviews:
            return reviews
        
        return []
    
    def _parse_review_element(self, element, company: str, idx: int) -> Optional[ReviewData]:
        """
        Parse a single review element
        
        Args:
            element: BeautifulSoup element
            company: Company name
            idx: Review index
            
        Returns:
            ReviewData object or None
        """
        try:
            # Extract rating (try multiple patterns)
            rating = 3.0  # Default
            
            # Try to find rating text or stars
            rating_elem = element.find('span', {'class': re.compile(r'rating|star', re.I)})
            if rating_elem:
                rating_text = rating_elem.get_text(strip=True)
                # Extract number from text like "5 stars" or "4.5"
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))
            else:
                # Count filled stars
                stars = element.find_all('span', {'class': re.compile(r'star.*fill|filled', re.I)})
                if stars:
                    rating = float(len(stars))
            
            # Extract review text (try multiple strategies)
            review_text = ""
            
            # Strategy 1: Look for review text in specific classes
            text_elem = element.find('p', {'class': re.compile(r'review.*text|content|body|description', re.I)})
            if not text_elem:
                # Strategy 2: Look for div with review content
                text_elem = element.find('div', {'class': re.compile(r'review.*text|content|body|description', re.I)})
            if not text_elem:
                # Strategy 3: Look for any paragraph
                text_elem = element.find('p')
            if not text_elem:
                # Strategy 4: Look for div with text content
                text_elem = element.find('div', {'class': re.compile(r'text|content', re.I)})
            if not text_elem:
                # Strategy 5: Get all text from element, filter out common non-review text
                all_text = element.get_text(separator=' ', strip=True)
                # Try to find the main review text (usually the longest paragraph)
                paragraphs = [p.strip() for p in all_text.split('\n') if len(p.strip()) > 20]
                if paragraphs:
                    # Get the longest paragraph as likely review text
                    review_text = max(paragraphs, key=len)
                    text_elem = None  # Already extracted, no need for text_elem
                else:
                    text_elem = None
            
            if text_elem:
                # text_elem is a BeautifulSoup element, use get_text method
                review_text = text_elem.get_text(separator=' ', strip=True)
            elif not review_text:
                # If we still don't have text, try getting all text from element
                review_text = element.get_text(separator=' ', strip=True)
            
            if not review_text or len(review_text) < 20:
                return None
            
            # Extract date
            date_str = datetime.now().strftime('%Y-%m-%d')
            date_elem = element.find('time') or element.find('span', {'class': re.compile(r'date|time', re.I)})
            if date_elem:
                date_text = date_elem.get('datetime') or date_elem.get_text(strip=True)
                if date_text:
                    # Try to parse date
                    try:
                        # Handle ISO format
                        if 'T' in date_text:
                            date_str = date_text.split('T')[0]
                        else:
                            # Try to parse common formats
                            from dateutil import parser
                            parsed_date = parser.parse(date_text)
                            date_str = parsed_date.strftime('%Y-%m-%d')
                    except:
                        pass
            
            # Extract user info
            user_elem = element.find('span', {'class': re.compile(r'author|user|name', re.I)})
            if not user_elem:
                user_elem = element.find('a', {'class': re.compile(r'author|user|name', re.I)})
            user_id = user_elem.get_text(strip=True) if user_elem else 'anonymous'
            
            # Generate unique review ID using text hash to avoid duplicates
            import hashlib
            text_hash = hashlib.md5(review_text.encode()).hexdigest()[:8]
            review_id = self.generate_review_id('clearsurance', company, int(text_hash, 16) % 10000)
            
            # Create ReviewData object (it will auto-detect tech_mentioned and claim_related)
            return ReviewData(
                review_id=review_id,
                company=company,
                rating=rating,
                date=date_str,
                review_text=review_text,
                source='clearsurance',
                user_id_hash=user_id  # Will be auto-hashed in __post_init__
            )
            
        except Exception as e:
            print(f"  ⚠ Error parsing review {idx}: {e}")
            return None


def main():
    """Test the scraper - Collects data for all target tech companies"""
    import yaml
    from pathlib import Path
    
    # Load config
    config_path = Path(__file__).parent.parent.parent / 'config.yaml'
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Get target tech companies from config
    tech_companies = config.get('scraping', {}).get('target_companies', {}).get('tech_driven', [])
    
    print("\n" + "="*70)
    print("Clearsurance Scraper - Tech Companies Collection")
    print("="*70)
    print(f"Target companies: {', '.join(tech_companies)}")
    print(f"\nNote: If Selenium fails, will automatically fallback to requests")
    print("="*70)
    
    # Create scraper
    scraper = ClearsuranceScraper(config)
    
    all_reviews = []
    
    # Collect data for each company
    for company in tech_companies:
        print(f"\n{'='*70}")
        print(f"Collecting data for: {company}")
        print(f"{'='*70}")
        
        try:
            reviews = scraper.scrape(company, max_reviews=200, claim_only=True)
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} reviews for {company}")
        except Exception as e:
            print(f"  ✗ Error collecting {company}: {e}")
    
    # Summary
    print(f"\n{'='*70}")
    print("COLLECTION SUMMARY")
    print("="*70)
    print(f"Total reviews collected: {len(all_reviews)}")
    
    if all_reviews:
        # Group by company
        from collections import Counter
        company_counts = Counter(r.company for r in all_reviews)
        print("\nBy company:")
        for company, count in company_counts.most_common():
            print(f"  {company}: {count} reviews")
        
        # Show sample review
        print(f"\nSample review:")
        sample = all_reviews[0]
        print(f"  Company: {sample.company}")
        print(f"  Rating: {sample.rating}")
        print(f"  Date: {sample.date}")
        print(f"  Tech mentioned: {sample.tech_mentioned}")
        print(f"  Claim related: {sample.claim_related}")
        print(f"  Text preview: {sample.review_text[:200]}...")
        
        # Save results
        import pandas as pd
        from datetime import datetime
        output_dir = Path(config['storage']['raw_data_path'])
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'clearsurance_tech_companies_{timestamp}.csv'
        df = pd.DataFrame([r.to_dict() for r in all_reviews])
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\n✓ Saved to: {output_file}")
    
    # Get statistics
    stats = scraper.get_statistics()
    print("\nOverall Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()

