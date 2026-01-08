"""Base scraper class and data structures for insurance review collection"""
import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import time
import random


@dataclass
class ReviewData:
    """Data structure for storing review information"""
    review_id: str
    company: str
    rating: float
    date: str
    review_text: str
    source: str
    user_id_hash: Optional[str] = None
    tech_mentioned: bool = False
    claim_related: bool = False
    
    # Keywords for detection
    TECH_KEYWORDS = [
        'ai', 'app', 'automated', 'algorithm', 'instant', 
        'digital', 'online', 'photo claim', 'artificial intelligence',
        'machine learning', 'bot', 'automatic'
    ]
    
    CLAIM_KEYWORDS = [
        'claim', 'settlement', 'payout', 'adjuster', 'filed',
        'denial', 'denied', 'approved', 'reimbursement', 'dispute',
        'filed a claim', 'claim process', 'claim settlement'
    ]
    
    def __post_init__(self):
        """Auto-detect tech_mentioned and claim_related after initialization"""
        self.detect_tech_mention()
        self.detect_claim_related()
        if self.user_id_hash:
            self.anonymize_user_id()
    
    def detect_tech_mention(self) -> bool:
        """Detect if review mentions technology-related terms"""
        text_lower = self.review_text.lower()
        self.tech_mentioned = any(
            keyword in text_lower for keyword in self.TECH_KEYWORDS
        )
        return self.tech_mentioned
    
    def detect_claim_related(self) -> bool:
        """Detect if review is claim-related"""
        text_lower = self.review_text.lower()
        self.claim_related = any(
            keyword in text_lower for keyword in self.CLAIM_KEYWORDS
        )
        return self.claim_related
    
    def anonymize_user_id(self):
        """Hash user ID for privacy protection"""
        if self.user_id_hash and not self._is_already_hashed():
            hashed = hashlib.sha256(self.user_id_hash.encode()).hexdigest()
            self.user_id_hash = hashed[:8]  # Keep first 8 characters
    
    def _is_already_hashed(self) -> bool:
        """Check if user_id_hash is already hashed (8 hex chars)"""
        return bool(re.match(r'^[a-f0-9]{8}$', self.user_id_hash))
    
    def to_dict(self) -> dict:
        """Convert to dictionary for CSV export"""
        return {
            'review_id': self.review_id,
            'company': self.company,
            'user_id_hash': self.user_id_hash or '',
            'rating': self.rating,
            'date': self.date,
            'review_text': self.review_text,
            'tech_mentioned': self.tech_mentioned,
            'claim_related': self.claim_related,
            'source': self.source
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ReviewData':
        """Create ReviewData from dictionary"""
        return cls(
            review_id=data['review_id'],
            company=data['company'],
            rating=float(data['rating']),
            date=data['date'],
            review_text=data['review_text'],
            source=data['source'],
            user_id_hash=data.get('user_id_hash') or None,
            tech_mentioned=data.get('tech_mentioned', False),
            claim_related=data.get('claim_related', False)
        )


class BaseScraper:
    """Base class for all scrapers"""
    
    def __init__(self, config: dict):
        """
        Initialize scraper with configuration
        
        Args:
            config: Configuration dictionary with scraping settings
        """
        self.config = config
        self.reviews: List[ReviewData] = []
        self.delay = config.get('scraping', {}).get('delay_between_requests', 2)
        self.max_retries = config.get('scraping', {}).get('max_retries', 3)
        self.timeout = config.get('scraping', {}).get('timeout', 30)
        
    def rate_limit(self):
        """Implement rate limiting with random jitter"""
        jitter = random.uniform(0, 0.5)
        time.sleep(self.delay + jitter)
    
    def generate_review_id(self, source: str, company: str, index: int) -> str:
        """
        Generate unique review ID
        
        Args:
            source: Source name (e.g., 'trustpilot', 'reddit')
            company: Company name
            index: Unique index number
            
        Returns:
            Formatted review ID string
        """
        source_prefix = source[:3].upper()
        timestamp = datetime.now().strftime('%Y%m%d')
        # Clean company name for use in ID
        company_clean = re.sub(r'[^a-zA-Z0-9]', '', company.lower())[:20]
        # Ensure index is non-negative
        index = max(0, int(index)) if isinstance(index, (int, float)) else 0
        return f"{source_prefix}_{company_clean}_{timestamp}_{index:04d}"
    
    def scrape(self, company: str, max_reviews: int = 100) -> List[ReviewData]:
        """
        Scrape reviews for a specific company
        
        Args:
            company: Company name to scrape
            max_reviews: Maximum number of reviews to collect
            
        Returns:
            List of ReviewData objects
        """
        raise NotImplementedError("Subclasses must implement scrape()")
    
    def save_reviews(self, filepath: str):
        """
        Save collected reviews to CSV
        
        Args:
            filepath: Path to save CSV file
        """
        import pandas as pd
        from pathlib import Path
        
        if not self.reviews:
            print("No reviews to save")
            return
        
        # Ensure directory exists
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            df = pd.DataFrame([review.to_dict() for review in self.reviews])
            df.to_csv(filepath, index=False, encoding='utf-8')
            print(f"Saved {len(self.reviews)} reviews to {filepath}")
        except Exception as e:
            print(f"Error saving reviews to {filepath}: {e}")
            raise
    
    def filter_claim_related(self) -> List[ReviewData]:
        """Filter only claim-related reviews"""
        return [r for r in self.reviews if r.claim_related]
    
    def get_statistics(self) -> dict:
        """Get scraping statistics"""
        total = len(self.reviews)
        claim_related = len([r for r in self.reviews if r.claim_related])
        tech_mentioned = len([r for r in self.reviews if r.tech_mentioned])
        both = len([r for r in self.reviews if r.claim_related and r.tech_mentioned])
        
        return {
            'total_reviews': total,
            'claim_related': claim_related,
            'tech_mentioned': tech_mentioned,
            'both_claim_and_tech': both,
            'claim_percentage': (claim_related / total * 100) if total > 0 else 0,
            'tech_percentage': (tech_mentioned / total * 100) if total > 0 else 0
        }

