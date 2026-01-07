"""Utility functions for web scraping"""
import random
import time
from typing import List
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'
]


def get_random_user_agent() -> str:
    """Get a random user agent string"""
    return random.choice(USER_AGENTS)


def create_selenium_driver(headless: bool = True) -> webdriver.Chrome:
    """
    Create a Selenium Chrome driver
    
    Args:
        headless: Whether to run in headless mode
        
    Returns:
        Chrome WebDriver instance
    """
    options = Options()
    
    if headless:
        options.add_argument('--headless')
    
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument(f'user-agent={get_random_user_agent()}')
    
    # Disable images for faster loading
    prefs = {
        'profile.managed_default_content_settings.images': 2,
        'disk-cache-size': 4096
    }
    options.add_experimental_option('prefs', prefs)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    return driver


def exponential_backoff(attempt: int, base_delay: float = 1.0, 
                       max_delay: float = 60.0) -> float:
    """
    Calculate exponential backoff delay
    
    Args:
        attempt: Attempt number (0-indexed)
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        
    Returns:
        Delay in seconds
    """
    delay = min(base_delay * (2 ** attempt), max_delay)
    # Add jitter
    jitter = random.uniform(0, delay * 0.1)
    return delay + jitter


def retry_request(func, max_retries: int = 3, base_delay: float = 1.0):
    """
    Retry a function with exponential backoff
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        base_delay: Base delay for exponential backoff
        
    Returns:
        Function result or None if all retries fail
    """
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"All {max_retries} attempts failed: {e}")
                return None
            
            delay = exponential_backoff(attempt, base_delay)
            print(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay:.2f}s...")
            time.sleep(delay)
    
    return None


def save_html_snapshot(html_content: str, filepath: str):
    """
    Save HTML content to file for debugging
    
    Args:
        html_content: HTML string
        filepath: Path to save file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Saved HTML snapshot to {filepath}")


def clean_text(text: str) -> str:
    """
    Clean text by removing extra whitespace and special characters
    
    Args:
        text: Input text
        
    Returns:
        Cleaned text
    """
    import re
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s.,!?;:\-\'"()]', '', text)
    
    return text.strip()


def normalize_rating(rating: float, source_scale: tuple = (1, 5), 
                     target_scale: tuple = (1, 5)) -> float:
    """
    Normalize rating from source scale to target scale
    
    Args:
        rating: Original rating
        source_scale: (min, max) of source scale
        target_scale: (min, max) of target scale
        
    Returns:
        Normalized rating
    """
    source_min, source_max = source_scale
    target_min, target_max = target_scale
    
    # Normalize to 0-1
    normalized = (rating - source_min) / (source_max - source_min)
    
    # Scale to target
    scaled = normalized * (target_max - target_min) + target_min
    
    return round(scaled, 2)

