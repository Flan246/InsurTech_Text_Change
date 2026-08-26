"""Test URL mapping for Clearsurance companies"""
import sys
from pathlib import Path
import yaml

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.scraper.clearsurance_scraper import ClearsuranceScraper

# Load config
config_path = project_root / 'config.yaml'
with open(config_path, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Create scraper
scraper = ClearsuranceScraper(config, use_selenium=False)

# Test companies
test_companies = ['Metromile', 'Root', 'Hippo']

print("="*70)
print("TESTING URL MAPPING")
print("="*70)

for company in test_companies:
    url = scraper.get_company_url(company)
    print(f"\n{company}:")
    print(f"  URL: {url}")
    
    # Check if it matches expected
    expected_urls = {
        'Metromile': '/insurance-company/metromile-58f0fb3814d666658ca3344d',
        'Root': '/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f',
        'Hippo': '/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb',
    }
    
    if company.lower() in expected_urls:
        expected = f"https://clearsurance.com{expected_urls[company.lower()]}"
        if url == expected:
            print(f"  ✅ Matches expected URL")
        else:
            print(f"  ⚠️  Does NOT match expected URL")
            print(f"  Expected: {expected}")

print("\n" + "="*70)
print("URL MAPPING TEST COMPLETE")
print("="*70)

