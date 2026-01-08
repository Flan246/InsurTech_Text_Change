"""Data collection modules for insurance reviews"""
from .base_scraper import ReviewData, BaseScraper
from .trustpilot_scraper import TrustpilotScraper
from .clearsurance_scraper import ClearsuranceScraper
from .reddit_scraper import RedditScraper

__all__ = [
    'ReviewData',
    'BaseScraper',
    'TrustpilotScraper',
    'ClearsuranceScraper',
    'RedditScraper'
]

