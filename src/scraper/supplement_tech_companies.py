"""Supplement data collection for Metromile, Root, and Hippo"""
import sys
from pathlib import Path
import yaml
from datetime import datetime
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.scraper.clearsurance_scraper import ClearsuranceScraper
from src.scraper.trustpilot_scraper import TrustpilotScraper
from src.scraper.base_scraper import ReviewData


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def supplement_tech_companies():
    """Supplement data collection for Metromile, Root, and Hippo"""
    
    print("="*70)
    print("SUPPLEMENT DATA COLLECTION: Metromile, Root, Hippo")
    print("="*70)
    
    # Load config
    config = load_config()
    
    # Target companies
    target_companies = ['Metromile', 'Root', 'Hippo']
    
    all_reviews = []
    
    # 1. Clearsurance (using updated URLs)
    print("\n[1/2] Clearsurance - Tech Companies (Updated URLs)")
    print("-"*70)
    clearsurance = ClearsuranceScraper(config, use_selenium=False)  # Use requests for now
    
    for company in target_companies:
        print(f"\n🎯 {company}...")
        try:
            reviews = clearsurance.scrape(
                company, 
                max_reviews=200,  # Try to get more
                claim_only=True
            )
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} reviews from Clearsurance")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # 2. Trustpilot (as backup)
    print("\n[2/2] Trustpilot - Tech Companies (Backup)")
    print("-"*70)
    trustpilot = TrustpilotScraper(config)
    
    for company in target_companies:
        print(f"\n🎯 {company}...")
        try:
            reviews = trustpilot.scrape(
                company, 
                max_reviews=200,
                claim_only=True
            )
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} reviews from Trustpilot")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Save results
    if all_reviews:
        output_dir = Path(config['storage']['raw_data_path'])
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'supplement_tech_companies_{timestamp}.csv'
        
        df = pd.DataFrame([r.to_dict() for r in all_reviews])
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        print("\n" + "="*70)
        print("COLLECTION SUMMARY")
        print("="*70)
        print(f"Total reviews collected: {len(all_reviews)}")
        
        # By company
        print("\nBy company:")
        company_counts = df['company'].value_counts()
        for company, count in company_counts.items():
            print(f"  {company}: {count} 条")
        
        # By source
        print("\nBy source:")
        source_counts = df['source'].value_counts()
        for source, count in source_counts.items():
            print(f"  {source}: {count} 条")
        
        print(f"\n✓ Saved to: {output_file}")
        print("\n✅ Supplement collection complete!")
        print("\n💡 Next step: Merge with existing data:")
        print(f"   python run_analysis.py --data \"data/raw/*.csv\"")
    else:
        print("\n⚠️ No reviews collected")


if __name__ == "__main__":
    supplement_tech_companies()

