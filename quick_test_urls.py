"""Quick test to see what URLs are being used"""
import yaml
from src.scraper.clearsurance_scraper import ClearsuranceScraper

# Load config
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Create scraper
scraper = ClearsuranceScraper(config, use_selenium=False)

# Test companies
companies = ['Metromile', 'Root', 'Hippo']

print("="*70)
print("URL MAPPING TEST")
print("="*70)

for company in companies:
    url = scraper.get_company_url(company)
    print(f"\n{company}:")
    print(f"  Generated URL: {url}")
    
    # Show what's in COMPANY_URLS
    company_lower = company.lower()
    if company_lower in scraper.COMPANY_URLS:
        print(f"  ✅ Found in COMPANY_URLS: {scraper.COMPANY_URLS[company_lower]}")
    else:
        print(f"  ⚠️  NOT found in COMPANY_URLS")
        print(f"  Available keys: {list(scraper.COMPANY_URLS.keys())}")

print("\n" + "="*70)

