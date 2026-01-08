"""Utility functions for web scraping"""
import os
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
    Create a Selenium Chrome driver with improved error handling
    
    Args:
        headless: Whether to run in headless mode
        
    Returns:
        Chrome WebDriver instance
        
    Raises:
        Exception: If driver creation fails
    """
    import os
    import platform
    
    options = Options()
    
    if headless:
        options.add_argument('--headless')
    
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument(f'user-agent={get_random_user_agent()}')
    
    # Additional options for better compatibility
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-extensions')
    
    # Disable images for faster loading
    prefs = {
        'profile.managed_default_content_settings.images': 2,
        'disk-cache-size': 4096
    }
    options.add_experimental_option('prefs', prefs)
    
    # Try multiple methods to create driver
    methods = [
        # Method 1: Use ChromeDriverManager (automatic)
        lambda: _create_driver_with_manager(options),
        # Method 2: Use system PATH ChromeDriver
        lambda: _create_driver_from_path(options),
        # Method 3: Try without service (if ChromeDriver in PATH)
        lambda: webdriver.Chrome(options=options),
    ]
    
    last_error = None
    for i, method in enumerate(methods, 1):
        try:
            print(f"  Trying method {i}...")
            driver = method()
            print(f"  ✓ Driver created successfully")
            return driver
        except Exception as e:
            last_error = e
            print(f"  ✗ Method {i} failed: {str(e)[:100]}")
            continue
    
    # If all methods failed, provide helpful error message
    error_msg = f"Failed to create Selenium driver after trying {len(methods)} methods.\n"
    error_msg += f"Last error: {last_error}\n\n"
    error_msg += "Possible solutions:\n"
    error_msg += "1. Make sure Chrome browser is installed\n"
    error_msg += "2. Try installing ChromeDriver manually:\n"
    error_msg += "   - Download from https://chromedriver.chromium.org/\n"
    error_msg += "   - Extract to a folder in your PATH\n"
    error_msg += "3. Or disable Selenium: use_selenium=False\n"
    
    raise Exception(error_msg)


def _create_driver_with_manager(options) -> webdriver.Chrome:
    """Create driver using ChromeDriverManager"""
    try:
        # Try to clear cache first
        import shutil
        cache_dir = os.path.join(os.path.expanduser('~'), '.wdm')
        if os.path.exists(cache_dir):
            try:
                # Only clear if it's causing issues
                pass
            except:
                pass
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)
    except Exception as e:
        raise Exception(f"ChromeDriverManager failed: {e}")


def _create_driver_from_path(options) -> webdriver.Chrome:
    """Create driver using ChromeDriver from system PATH"""
    import shutil
    chromedriver_path = shutil.which('chromedriver')
    if chromedriver_path:
        service = Service(chromedriver_path)
        return webdriver.Chrome(service=service, options=options)
    else:
        raise Exception("ChromeDriver not found in PATH")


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
    from pathlib import Path
    
    try:
        # Ensure directory exists
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"Saved HTML snapshot to {filepath}")
    except Exception as e:
        print(f"Error saving HTML snapshot to {filepath}: {e}")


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
        
    Raises:
        ValueError: If scales are invalid
    """
    try:
        source_min, source_max = source_scale
        target_min, target_max = target_scale
        
        # Validate scales
        if source_max <= source_min or target_max <= target_min:
            raise ValueError("Invalid scale: max must be greater than min")
        
        # Clamp rating to source scale
        rating = max(source_min, min(source_max, rating))
        
        # Normalize to 0-1
        normalized = (rating - source_min) / (source_max - source_min)
        
        # Scale to target
        scaled = normalized * (target_max - target_min) + target_min
        
        return round(scaled, 2)
    except (TypeError, ValueError) as e:
        raise ValueError(f"Error normalizing rating: {e}")

