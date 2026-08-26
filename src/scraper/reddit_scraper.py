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
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/html, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.reddit.com/'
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
            if len(reviews_collected) >= max_reviews:
                break
                
            print(f"  Searching r/{subreddit}...")
            
            for term in search_terms:
                if len(reviews_collected) >= max_reviews:
                    break
                
                print(f"    Query: '{term}'")
                posts = self._search_subreddit(subreddit, term, 
                                              limit=min(25, max_reviews - len(reviews_collected)))
                
                parsed_count = 0
                for post in posts:
                    review = self._parse_post(post, company or 'General')
                    if review:
                        if not claim_only or review.claim_related:
                            reviews_collected.append(review)
                            parsed_count += 1
                            
                            if len(reviews_collected) >= max_reviews:
                                break
                
                if parsed_count > 0:
                    print(f"      Found {parsed_count} relevant posts")
                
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
                'limit': min(limit, 100),  # Reddit API max is 100
                'sort': 'relevance',
                't': 'all'
            }
            
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for rate limiting or errors
            if 'error' in data:
                error_msg = data.get('message', 'Unknown error')
                print(f"  Reddit API error for r/{subreddit}: {error_msg}")
                return []
            
            posts = data.get('data', {}).get('children', [])
            
            if not posts:
                print(f"  No posts found for '{query}' in r/{subreddit}")
            
            return [post['data'] for post in posts if 'data' in post]
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                print(f"  Rate limited by Reddit. Waiting before retry...")
                time.sleep(60)  # Wait 1 minute for rate limit
            print(f"  HTTP error searching r/{subreddit}: {e}")
            return []
        except requests.exceptions.Timeout:
            print(f"  Timeout searching r/{subreddit}")
            return []
        except requests.RequestException as e:
            print(f"  Error searching r/{subreddit}: {e}")
            return []
        except (KeyError, ValueError) as e:
            print(f"  Error parsing Reddit response for r/{subreddit}: {e}")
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
            # Extract post content - try multiple fields
            title = post.get('title', '')
            selftext = post.get('selftext', '')
            
            # Some posts might have text in different fields
            if not selftext:
                selftext = post.get('body', '')  # For comments
            
            # Combine title and text
            content = f"{title}. {selftext}".strip()
            
            # Remove Reddit-specific formatting
            content = content.replace('[removed]', '').replace('[deleted]', '')
            content = content.strip()
            
            if len(content) < 50:
                return None
            
            # Extract metadata with fallbacks
            post_id = post.get('id', '')
            author = post.get('author', 'unknown')
            
            # Handle deleted/removed posts
            if author in ['[deleted]', '[removed]']:
                author = 'anonymous'
            
            created_utc = post.get('created_utc', 0)
            if not created_utc:
                created_utc = post.get('created', 0)
            
            score = post.get('score', 0)
            if score is None:
                score = 0
            
            # Convert timestamp to date
            try:
                if created_utc:
                    date_str = datetime.fromtimestamp(created_utc).strftime('%Y-%m-%d')
                else:
                    date_str = datetime.now().strftime('%Y-%m-%d')
            except (ValueError, OSError):
                date_str = datetime.now().strftime('%Y-%m-%d')
            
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
            
            # Generate review ID using post_id if available, otherwise timestamp
            if post_id:
                try:
                    # Try to use post_id as integer index
                    index = int(post_id, 36) if post_id else int(created_utc)
                except (ValueError, TypeError):
                    index = int(created_utc) if created_utc else 0
            else:
                index = int(created_utc) if created_utc else 0
            
            review_id = self.generate_review_id('reddit', company, index)
            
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
            
        except KeyError as e:
            print(f"    Error parsing Reddit post (missing key {e}): {post.get('id', 'unknown')}")
            return None
        except Exception as e:
            print(f"    Error parsing Reddit post: {e}")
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

