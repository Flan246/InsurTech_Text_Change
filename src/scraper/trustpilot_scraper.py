"""Trustpilot scraper for insurance company reviews"""
import requests
from bs4 import BeautifulSoup
from typing import List, Optional
from datetime import datetime
import re

from .base_scraper import BaseScraper, ReviewData


class TrustpilotScraper(BaseScraper):
    """Scraper for Trustpilot insurance reviews"""
    
    BASE_URL = "https://www.trustpilot.com"
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def get_company_url(self, company: str) -> str:
        """
        Convert company name to Trustpilot URL
        
        Args:
            company: Company name (e.g., "Lemonade")
            
        Returns:
            Trustpilot review URL
        """
        # Common insurance company mappings
        url_mappings = {
            'lemonade': 'lemonade.com',
            'root': 'joinroot.com',
            'metromile': 'metromile.com',
            'progressive': 'progressive.com',
            'geico': 'geico.com',
            'state farm': 'statefarm.com',
            'allstate': 'allstate.com'
        }
        
        company_lower = company.lower()
        domain = url_mappings.get(company_lower, f"{company_lower.replace(' ', '')}.com")
        return f"{self.BASE_URL}/review/{domain}"
    
    def scrape(self, company: str, max_reviews: int = 100, 
               claim_only: bool = True) -> List[ReviewData]:
        """
        Scrape Trustpilot reviews for a company
        
        Args:
            company: Company name
            max_reviews: Maximum number of reviews to collect
            claim_only: If True, only return claim-related reviews
            
        Returns:
            List of ReviewData objects
        """
        print(f"Scraping Trustpilot for {company}...")
        company_url = self.get_company_url(company)
        reviews_collected = []
        page = 1
        
        while len(reviews_collected) < max_reviews:
            try:
                page_url = f"{company_url}?page={page}"
                print(f"  Fetching page {page}...")
                
                response = self.session.get(page_url, timeout=self.timeout)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try multiple selector strategies for Trustpilot's current structure
                review_cards = []
                
                # Strategy 1: Look for article elements with review-related classes
                review_cards = soup.find_all('article', {'class': re.compile('review', re.I)})
                
                # Strategy 2: Look for div elements with data-review-id attribute
                if not review_cards:
                    review_cards = soup.find_all('div', {'data-review-id': True})
                
                # Strategy 3: Look for section elements with review classes
                if not review_cards:
                    review_cards = soup.find_all('section', {'class': re.compile('review', re.I)})
                
                # Strategy 4: Look for any element with review in class name
                if not review_cards:
                    review_cards = soup.find_all(attrs={'class': re.compile('review', re.I)})
                    # Filter to parent containers (avoid nested elements)
                    review_cards = [card for card in review_cards if card.name in ['article', 'div', 'section']]
                
                # Debug: Save HTML snapshot for first page if no reviews found
                if not review_cards and page == 1:
                    debug_path = 'debug_trustpilot_page1.html'
                    with open(debug_path, 'w', encoding='utf-8') as f:
                        f.write(soup.prettify())
                    print(f"  DEBUG: No reviews found. Saved HTML to {debug_path} for inspection")
                    print(f"  DEBUG: Page URL: {page_url}")
                    print(f"  DEBUG: Response status: {response.status_code}")
                    print(f"  DEBUG: Response length: {len(response.content)} bytes")
                    
                    # Try to find any potential review-related elements
                    all_articles = soup.find_all('article')
                    all_divs_with_id = soup.find_all('div', id=True)
                    print(f"  DEBUG: Found {len(all_articles)} article elements")
                    print(f"  DEBUG: Found {len(all_divs_with_id)} divs with IDs")
                    
                    # Check if page might be JavaScript-rendered
                    if 'loading' in soup.get_text().lower() or len(soup.find_all('script')) > 10:
                        print(f"  DEBUG: Page appears to use JavaScript. May need Selenium for dynamic content.")
                
                if not review_cards:
                    print(f"  No more reviews found on page {page}")
                    break
                
                for idx, card in enumerate(review_cards):
                    review = self._parse_review_card(card, company, page, idx)
                    if review:
                        # Filter if claim_only is True
                        if not claim_only or review.claim_related:
                            reviews_collected.append(review)
                        
                        if len(reviews_collected) >= max_reviews:
                            break
                
                page += 1
                self.rate_limit()
                
            except requests.RequestException as e:
                print(f"  Error fetching page {page}: {e}")
                break
        
        self.reviews.extend(reviews_collected)
        print(f"Collected {len(reviews_collected)} reviews from Trustpilot")
        return reviews_collected
    
    def _parse_review_card(self, card, company: str, page: int, 
                          idx: int) -> Optional[ReviewData]:
        """
        Parse individual review card
        
        Args:
            card: BeautifulSoup element for review card
            company: Company name
            page: Page number
            idx: Review index on page
            
        Returns:
            ReviewData object or None if parsing fails
        """
        try:
            # Extract rating (1-5 stars) - try multiple strategies
            rating = 3.0
            rating_text = None
            
            # Strategy 1: data-rating attribute
            rating_elem = card.find(attrs={'data-rating': True})
            if rating_elem:
                rating_text = rating_elem.get('data-rating')
            
            # Strategy 2: star-rating class with data-rating
            if not rating_text:
                rating_elem = card.find('div', {'class': re.compile('star', re.I)})
                if rating_elem:
                    rating_text = rating_elem.get('data-rating') or rating_elem.get('data-service-review-rating')
            
            # Strategy 3: Look for img with alt text containing rating
            if not rating_text:
                rating_img = card.find('img', {'alt': re.compile(r'rated|star', re.I)})
                if rating_img:
                    alt_text = rating_img.get('alt', '')
                    rating_match = re.search(r'(\d+)', alt_text)
                    if rating_match:
                        rating_text = rating_match.group(1)
            
            # Strategy 4: Look for aria-label with rating
            if not rating_text:
                rating_elem = card.find(attrs={'aria-label': re.compile(r'(\d+)\s*star', re.I)})
                if rating_elem:
                    aria_label = rating_elem.get('aria-label', '')
                    rating_match = re.search(r'(\d+)', aria_label)
                    if rating_match:
                        rating_text = rating_match.group(1)
            
            if rating_text:
                try:
                    rating = float(rating_text)
                    # Ensure rating is between 1 and 5
                    rating = max(1.0, min(5.0, rating))
                except (ValueError, TypeError):
                    rating = 3.0
            
            # Extract review text - try multiple strategies
            review_text = ""
            
            # Strategy 1: review-content class
            text_elem = card.find('p', {'class': re.compile('review.*content|content.*review', re.I)})
            if not text_elem:
                text_elem = card.find('div', {'class': re.compile('review.*content|content.*review', re.I)})
            
            # Strategy 2: reviewText class
            if not text_elem:
                text_elem = card.find(attrs={'class': re.compile('reviewText', re.I)})
            
            # Strategy 3: Look for paragraph or div with review text
            if not text_elem:
                # Try to find the main text content
                text_elem = card.find('p', string=re.compile(r'.{20,}'))  # At least 20 chars
                if not text_elem:
                    text_elem = card.find('div', string=re.compile(r'.{20,}'))
            
            # Strategy 4: Get all text and filter
            if not text_elem:
                all_text = card.get_text(separator=' ', strip=True)
                # Try to extract meaningful text (longest paragraph-like segment)
                sentences = re.split(r'[.!?]\s+', all_text)
                if sentences:
                    # Get the longest sentence that's likely the review
                    review_text = max(sentences, key=len) if sentences else ""
                else:
                    review_text = all_text[:500]  # Limit to first 500 chars
            else:
                review_text = text_elem.get_text(separator=' ', strip=True)
            
            # Clean up review text
            review_text = re.sub(r'\s+', ' ', review_text).strip()
            
            if not review_text or len(review_text) < 20:
                return None
            
            # Extract date - try multiple strategies
            date_str = datetime.now().strftime('%Y-%m-%d')
            
            # Strategy 1: time element with datetime
            date_elem = card.find('time')
            if date_elem:
                date_str = date_elem.get('datetime', '')
                if date_str:
                    date_str = date_str.split('T')[0]  # Get YYYY-MM-DD part
            
            # Strategy 2: Look for date in data attributes
            if not date_str or date_str == datetime.now().strftime('%Y-%m-%d'):
                date_elem = card.find(attrs={'data-review-date': True})
                if date_elem:
                    date_str = date_elem.get('data-review-date', '')
                    if date_str:
                        date_str = date_str.split('T')[0]
            
            # Strategy 3: Look for date text and parse
            if not date_str or date_str == datetime.now().strftime('%Y-%m-%d'):
                date_text_elem = card.find(string=re.compile(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}'))
                if date_text_elem:
                    date_match = re.search(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})', str(date_text_elem))
                    if date_match:
                        # Try to parse the date (optional: requires python-dateutil)
                        try:
                            from dateutil import parser
                            date_str = parser.parse(date_text_elem, fuzzy=True).strftime('%Y-%m-%d')
                        except (ImportError, ValueError, TypeError):
                            pass
            
            # Extract user ID (optional, will be hashed)
            user_id = None
            user_elem = card.find('a', {'href': re.compile('/users/')})
            if not user_elem:
                user_elem = card.find('a', {'href': re.compile('/profile/')})
            
            if user_elem:
                user_link = user_elem.get('href', '')
                user_match = re.search(r'/(?:users|profile)/([^/]+)', user_link)
                if user_match:
                    user_id = user_match.group(1)
            
            # Generate review ID
            review_id = self.generate_review_id('trustpilot', company, 
                                                page * 20 + idx)
            
            # Create ReviewData object
            review = ReviewData(
                review_id=review_id,
                company=company,
                rating=rating,
                date=date_str,
                review_text=review_text,
                source='trustpilot',
                user_id_hash=user_id
            )
            
            return review
            
        except Exception as e:
            print(f"    Error parsing review {idx} on page {page}: {e}")
            return None


if __name__ == "__main__":
    # Test scraper
    import yaml
    from pathlib import Path
    
    # Find config.yaml in project root (works when run as module or script)
    project_root = Path(__file__).parent.parent.parent
    config_path = project_root / 'config.yaml'
    
    if not config_path.exists():
        # Fallback to current directory
        config_path = Path('config.yaml')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: config.yaml not found at {config_path}")
        print("Please ensure config.yaml exists in the project root directory.")
        exit(1)
    
    scraper = TrustpilotScraper(config)
    reviews = scraper.scrape('lemonade', max_reviews=10)
    
    print(f"\nCollected {len(reviews)} reviews")
    print("\nStatistics:")
    stats = scraper.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    if reviews:
        print("\nSample review:")
        sample = reviews[0]
        print(f"  Company: {sample.company}")
        print(f"  Rating: {sample.rating}")
        print(f"  Date: {sample.date}")
        print(f"  Claim-related: {sample.claim_related}")
        print(f"  Tech-mentioned: {sample.tech_mentioned}")
        print(f"  Text: {sample.review_text[:200]}...")

