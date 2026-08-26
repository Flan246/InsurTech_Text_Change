"""Quick script to check review quality"""
import pandas as pd
from pathlib import Path
import glob

# Find the most recent CSV file
csv_files = glob.glob('data/raw/*clearsurance*.csv') + glob.glob('data/raw/*insurance_reviews*.csv')
if csv_files:
    latest_file = max(csv_files, key=lambda x: Path(x).stat().st_mtime)
    print(f"Loading: {latest_file}\n")
    
    df = pd.read_csv(latest_file)
    
    # Filter Clearsurance reviews
    if 'source' in df.columns:
        clearsurance_df = df[df['source'] == 'clearsurance']
    else:
        clearsurance_df = df
    
    print(f"Total Clearsurance reviews: {len(clearsurance_df)}")
    print(f"\nSample reviews analysis:\n")
    
    # Show first 5 reviews
    for idx, row in clearsurance_df.head(5).iterrows():
        print(f"Review {idx + 1}:")
        print(f"  Text: {row['review_text'][:150]}...")
        print(f"  Claim related: {row.get('claim_related', 'N/A')}")
        print(f"  Tech mentioned: {row.get('tech_mentioned', 'N/A')}")
        
        # Check keywords manually
        text_lower = str(row['review_text']).lower()
        claim_keywords = ['claim', 'settlement', 'payout', 'adjuster', 'filed', 'denial', 'approved']
        tech_keywords = ['app', 'digital', 'online', 'ai', 'automated', 'instant']
        
        found_claim = [kw for kw in claim_keywords if kw in text_lower]
        found_tech = [kw for kw in tech_keywords if kw in text_lower]
        
        print(f"  Found claim keywords: {found_claim}")
        print(f"  Found tech keywords: {found_tech}")
        print()
else:
    print("No CSV files found. Run the scraper first.")

