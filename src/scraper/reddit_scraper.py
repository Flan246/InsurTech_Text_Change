"""Reddit scraper for insurance discussions"""
import requests
from typing import List, Optional
from datetime import datetime
import time

from .base_scraper import BaseScraper, ReviewData


class RedditScraper(BaseScraper):
    """Scraper for Reddit insurance discussions"""
    
    BASE_URL = "https://www.reddit.com"
    API_URL = "https://www.reddit.com"
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'InsurTech-Research/1.0'
        })
        self.subreddits = ['Insurance', 'insurancepros', 'legaladvice']
    
    def scrape(self, company: str = None, max_reviews: int = 100,
               claim_only: bool = True) -> List[ReviewData]:
        """
        Scrape Reddit posts and comments
        
        Args:
            company: Company name (optional, will search all if None)
            max_reviews: Maximum number of posts/comments to collect
            claim_only: If True, only return claim-related content
            
        Returns:
            List of ReviewData objects
        """
        print(f"Scraping Reddit for insurance discussions...")
        reviews_collected = []
        
        # Search terms based on company
        if company:
            search_terms = [
                f"{company} claim",
                f"{company} claims process",
                f"{company} settlement"
            ]
        else:
            search_terms = [
                "insurance claim AI",
                "insurance claim automated",
                "insurance adjuster",
                "claim settlement process"
            ]
        
        for subreddit in self.subreddits:
            for term in search_terms:
                if len(reviews_collected) >= max_reviews:
                    break
                
                posts = self._search_subreddit(subreddit, term, 
                                              limit=min(25, max_reviews - len(reviews_collected)))
                
                for post in posts:
                    review = self._parse_post(post, company or 'General')
                    if review:
                        if not claim_only or review.claim_related:
                            reviews_collected.append(review)
                            
                            if len(reviews_collected) >= max_reviews:
                                break
                
                self.rate_limit()
        
        self.reviews.extend(reviews_collected)
        print(f"Collected {len(reviews_collected)} posts/comments from Reddit")
        return reviews_collected
    
    def _search_subreddit(self, subreddit: str, query: str, 
                         limit: int = 25) -> List[dict]:
        """
        Search a subreddit for posts
        
        Args:
            subreddit: Subreddit name
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of post dictionaries
        """
        try:
            # Use Reddit's JSON API (no authentication needed for public posts)
            url = f"{self.API_URL}/r/{subreddit}/search.json"
            params = {
                'q': query,
                'restrict_sr': '1',
                'limit': limit,
                'sort': 'relevance',
                't': 'all'
            }
            
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            posts = data.get('data', {}).get('children', [])
            
            return [post['data'] for post in posts]
            
        except requests.RequestException as e:
            print(f"  Error searching r/{subreddit}: {e}")
            return []
    
    def _parse_post(self, post: dict, company: str) -> Optional[ReviewData]:
        """
        Parse Reddit post data
        
        Args:
            post: Reddit post dictionary
            company: Company name
            
        Returns:
            ReviewData object or None
        """
        try:
            # Extract post content
            title = post.get('title', '')
            selftext = post.get('selftext', '')
            content = f"{title}. {selftext}".strip()
            
            if len(content) < 50:
                return None
            
            # Extract metadata
            post_id = post.get('id', '')
            author = post.get('author', 'unknown')
            created_utc = post.get('created_utc', 0)
            score = post.get('score', 0)
            
            # Convert timestamp to date
            date_str = datetime.fromtimestamp(created_utc).strftime('%Y-%m-%d')
            
            # Convert score to rating (normalize to 1-5 scale)
            # Use log scale for upvotes: score 0-1 -> 1 star, 2-10 -> 2 stars, etc.
            if score < 0:
                rating = 1.0
            elif score <= 1:
                rating = 2.0
            elif score <= 10:
                rating = 3.0
            elif score <= 50:
                rating = 4.0
            else:
                rating = 5.0
            
            # Generate review ID
            review_id = self.generate_review_id('reddit', company, 
                                                int(created_utc))
            
            # Create ReviewData object
            review = ReviewData(
                review_id=review_id,
                company=company,
                rating=rating,
                date=date_str,
                review_text=content,
                source='reddit',
                user_id_hash=author
            )
            
            return review
            
        except Exception as e:
            print(f"    Error parsing Reddit post: {e}")
            return None


if __name__ == "__main__":
    # Test scraper
    import yaml
    
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    scraper = RedditScraper(config)
    reviews = scraper.scrape(max_reviews=20)
    
    print(f"\nCollected {len(reviews)} posts")
    print("\nStatistics:")
    stats = scraper.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    if reviews:
        print("\nSample post:")
        sample = reviews[0]
        print(f"  Company: {sample.company}")
        print(f"  Rating: {sample.rating}")
        print(f"  Date: {sample.date}")
        print(f"  Claim-related: {sample.claim_related}")
        print(f"  Tech-mentioned: {sample.tech_mentioned}")
        print(f"  Text: {sample.review_text[:300]}...")

