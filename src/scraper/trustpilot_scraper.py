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
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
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
                review_cards = soup.find_all('article', {'class': re.compile('review')})
                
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
            # Extract rating (1-5 stars)
            rating_elem = card.find('div', {'class': re.compile('star-rating')})
            rating_text = rating_elem.get('data-rating') if rating_elem else None
            if not rating_text:
                rating_img = card.find('img', {'alt': re.compile('Rated')})
                if rating_img:
                    rating_match = re.search(r'Rated (\d+)', rating_img.get('alt', ''))
                    rating_text = rating_match.group(1) if rating_match else None
            
            rating = float(rating_text) if rating_text else 3.0
            
            # Extract review text
            text_elem = card.find('p', {'class': re.compile('review-content')})
            if not text_elem:
                text_elem = card.find('div', {'class': re.compile('review-content')})
            
            review_text = text_elem.get_text(strip=True) if text_elem else ""
            
            if not review_text or len(review_text) < 20:
                return None
            
            # Extract date
            date_elem = card.find('time')
            date_str = date_elem.get('datetime', '') if date_elem else ''
            if date_str:
                date_str = date_str.split('T')[0]  # Get YYYY-MM-DD part
            else:
                date_str = datetime.now().strftime('%Y-%m-%d')
            
            # Extract user ID (optional, will be hashed)
            user_elem = card.find('a', {'href': re.compile('/users/')})
            user_id = None
            if user_elem:
                user_link = user_elem.get('href', '')
                user_match = re.search(r'/users/([^/]+)', user_link)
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
            print(f"    Error parsing review: {e}")
            return None


if __name__ == "__main__":
    # Test scraper
    import yaml
    
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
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

