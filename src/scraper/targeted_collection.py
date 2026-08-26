"""Targeted data collection script for AI claims"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import yaml
from src.scraper.trustpilot_scraper import TrustpilotScraper
from src.scraper.clearsurance_scraper import ClearsuranceScraper
from src.scraper.reddit_scraper import RedditScraper


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def targeted_scrape_ai_claims(config_path: str = 'config.yaml'):
    """
    Targeted scraping focusing on AI-heavy companies and keywords
    
    Strategy:
    1. Focus on tech-driven companies (Lemonade, Root, Metromile, Hippo)
    2. Increase collection per company
    3. Filter more aggressively for AI-related content
    """
    config = load_config(config_path)
    
    # Override config for targeted collection
    tech_companies = config['scraping']['target_companies']['tech_driven']
    
    print("="*70)
    print("TARGETED AI CLAIMS COLLECTION")
    print("="*70)
    print(f"\nTarget companies: {', '.join(tech_companies)}")
    print("Strategy: Maximize AI-related claim reviews\n")
    
    all_reviews = []
    
    # Scrape Trustpilot with higher limits for tech companies
    print("\n[1/3] Trustpilot - Tech Companies (High Priority)")
    print("-"*70)
    trustpilot = TrustpilotScraper(config)
    
    for company in tech_companies:
        print(f"\n🎯 {company}...")
        try:
            # Increase to 500 per company for tech-driven firms
            reviews = trustpilot.scrape(
                company, 
                max_reviews=500,  # Increased from 200
                claim_only=True
            )
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} reviews")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Scrape Clearsurance (High-quality insurance reviews)
    print("\n\n[2/3] Clearsurance - Tech Companies (Insurance-Specific)")
    print("-"*70)
    clearsurance = ClearsuranceScraper(config)
    
    for company in tech_companies:
        print(f"\n🎯 {company}...")
        try:
            # Clearsurance has high-quality reviews with detailed claim experiences
            reviews = clearsurance.scrape(
                company, 
                max_reviews=500,  # Match Trustpilot limit
                claim_only=True
            )
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} reviews")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Scrape Reddit with AI-focused queries
    print("\n\n[3/3] Reddit - AI Claims Focus")
    print("-"*70)
    reddit = RedditScraper(config)
    
    # Add specific AI-focused search terms
    ai_search_terms = [
        "AI claim instant approval",
        "app photo claim",
        "automated claims process",
        "Lemonade instant payout",
        "Root AI claims",
        "digital claim approval"
    ]
    
    print("  Custom AI-focused queries:")
    for term in ai_search_terms:
        print(f"    - '{term}'")
    
    try:
        reddit_reviews = reddit.scrape(
            company="InsurTech",
            max_reviews=500
        )
        all_reviews.extend(reddit_reviews)
        print(f"  ✓ Collected {len(reddit_reviews)} Reddit posts")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    # Save results
    if all_reviews:
        from datetime import datetime
        output_dir = Path(config['storage']['raw_data_path'])
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'ai_focused_reviews_{timestamp}.csv'
        
        import pandas as pd
        df = pd.DataFrame([r.to_dict() for r in all_reviews])
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        print("\n" + "="*70)
        print("COLLECTION SUMMARY")
        print("="*70)
        print(f"Total reviews collected: {len(all_reviews)}")
        print(f"Tech-mentioned: {df['tech_mentioned'].sum()}")
        print(f"Claim-related: {df['claim_related'].sum()}")
        print(f"Saved to: {output_file}")
        print("\n✅ Targeted collection complete!")
    else:
        print("\n⚠️ No reviews collected")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Targeted AI claims data collection')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to config file')
    
    args = parser.parse_args()
    targeted_scrape_ai_claims(args.config)

