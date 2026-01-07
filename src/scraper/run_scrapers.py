"""Main script to run all scrapers and collect data"""
import argparse
import yaml
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List

from .trustpilot_scraper import TrustpilotScraper
from .reddit_scraper import RedditScraper
from .base_scraper import ReviewData


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def run_all_scrapers(config: dict, max_per_company: int = 200,
                    max_per_source: int = 500) -> List[ReviewData]:
    """
    Run all configured scrapers
    
    Args:
        config: Configuration dictionary
        max_per_company: Max reviews per company
        max_per_source: Max reviews per source
        
    Returns:
        Combined list of all reviews
    """
    all_reviews = []
    
    # Get target companies from config
    tech_companies = config.get('scraping', {}).get('target_companies', {}).get('tech_driven', [])
    traditional_companies = config.get('scraping', {}).get('target_companies', {}).get('traditional_hybrid', [])
    companies = tech_companies + traditional_companies
    
    print(f"\n{'='*60}")
    print("Starting data collection...")
    print(f"Target companies: {', '.join(companies)}")
    print(f"Max per company: {max_per_company}")
    print(f"{'='*60}\n")
    
    # 1. Trustpilot Scraper
    print("\n[1/2] Trustpilot Scraper")
    print("-" * 60)
    trustpilot = TrustpilotScraper(config)
    
    for company in companies:
        print(f"\nScraping {company}...")
        try:
            reviews = trustpilot.scrape(company, max_reviews=max_per_company, 
                                       claim_only=True)
            all_reviews.extend(reviews)
            print(f"  ✓ Collected {len(reviews)} claim-related reviews")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    print(f"\nTrustpilot total: {len(trustpilot.reviews)} reviews")
    
    # 2. Reddit Scraper
    print("\n[2/2] Reddit Scraper")
    print("-" * 60)
    reddit = RedditScraper(config)
    
    try:
        reviews = reddit.scrape(max_reviews=max_per_source, claim_only=True)
        all_reviews.extend(reviews)
        print(f"  ✓ Collected {len(reviews)} claim-related posts")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print(f"\n{'='*60}")
    print(f"Total reviews collected: {len(all_reviews)}")
    print(f"{'='*60}\n")
    
    return all_reviews


def save_combined_data(reviews: List[ReviewData], output_dir: str = 'data/raw'):
    """
    Save combined review data
    
    Args:
        reviews: List of ReviewData objects
        output_dir: Output directory
    """
    if not reviews:
        print("No reviews to save")
        return
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Convert to DataFrame
    df = pd.DataFrame([review.to_dict() for review in reviews])
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filepath = Path(output_dir) / f'insurance_reviews_{timestamp}.csv'
    
    # Save to CSV
    df.to_csv(filepath, index=False, encoding='utf-8')
    print(f"\n✓ Saved {len(reviews)} reviews to: {filepath}")
    
    # Print statistics
    print("\n" + "="*60)
    print("DATA COLLECTION SUMMARY")
    print("="*60)
    
    print(f"\nTotal reviews: {len(df)}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    
    print(f"\nBy source:")
    print(df['source'].value_counts().to_string())
    
    print(f"\nBy company:")
    print(df['company'].value_counts().to_string())
    
    print(f"\nClaim-related: {df['claim_related'].sum()} ({df['claim_related'].sum()/len(df)*100:.1f}%)")
    print(f"Tech-mentioned: {df['tech_mentioned'].sum()} ({df['tech_mentioned'].sum()/len(df)*100:.1f}%)")
    print(f"Both: {((df['claim_related']) & (df['tech_mentioned'])).sum()}")
    
    print(f"\nAverage rating: {df['rating'].mean():.2f}")
    print(f"Rating distribution:")
    print(df['rating'].value_counts().sort_index().to_string())
    
    print(f"\nAverage review length: {df['review_text'].str.len().mean():.0f} characters")
    
    # Save summary statistics
    summary_path = Path(output_dir) / f'summary_{timestamp}.txt'
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("DATA COLLECTION SUMMARY\n")
        f.write("="*60 + "\n\n")
        f.write(f"Total reviews: {len(df)}\n")
        f.write(f"Date range: {df['date'].min()} to {df['date'].max()}\n\n")
        f.write("By source:\n")
        f.write(df['source'].value_counts().to_string() + "\n\n")
        f.write("By company:\n")
        f.write(df['company'].value_counts().to_string() + "\n\n")
        f.write(f"Claim-related: {df['claim_related'].sum()} ({df['claim_related'].sum()/len(df)*100:.1f}%)\n")
        f.write(f"Tech-mentioned: {df['tech_mentioned'].sum()} ({df['tech_mentioned'].sum()/len(df)*100:.1f}%)\n")
    
    print(f"\n✓ Saved summary to: {summary_path}")
    print("="*60 + "\n")


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description='Run insurance review scrapers')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--max-per-company', type=int, default=200,
                       help='Maximum reviews per company')
    parser.add_argument('--max-per-source', type=int, default=500,
                       help='Maximum reviews per source (e.g., Reddit)')
    parser.add_argument('--output', type=str, default='data/raw',
                       help='Output directory')
    
    args = parser.parse_args()
    
    # Load configuration
    print("Loading configuration...")
    config = load_config(args.config)
    
    # Run scrapers
    reviews = run_all_scrapers(config, args.max_per_company, args.max_per_source)
    
    # Save combined data
    if reviews:
        save_combined_data(reviews, args.output)
    else:
        print("\n⚠ No reviews collected!")


if __name__ == "__main__":
    main()

