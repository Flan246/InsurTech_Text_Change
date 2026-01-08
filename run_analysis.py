"""Main script to run the complete analysis pipeline"""
import argparse
import yaml
import pandas as pd
from pathlib import Path
import sys
import glob

sys.path.append('src')

from preprocessing.cleaner import TextCleaner
from preprocessing.classifier import ClaimClassifier
from preprocessing.feature_extractor import FeatureExtractor
from analysis.sentiment_analyzer import SentimentAnalyzer
from analysis.topic_modeling import TopicModeler
from analysis.comparative_analysis import ComparativeAnalyzer
from visualization.plots import Visualizer


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_data_files(data_path: str) -> pd.DataFrame:
    """
    Load data from CSV file(s), supporting wildcard patterns
    
    Args:
        data_path: Path to CSV file or wildcard pattern (e.g., 'data/raw/*.csv')
        
    Returns:
        Combined DataFrame from all matching files
    """
    # Use glob to handle wildcard patterns (works on all platforms)
    matching_files = glob.glob(data_path)
    
    if not matching_files:
        # If no matches, try treating it as a literal path
        if Path(data_path).exists():
            matching_files = [data_path]
        else:
            raise FileNotFoundError(
                f"No files found matching pattern: {data_path}\n"
                f"Please check the path and try again."
            )
    
    print(f"  Found {len(matching_files)} file(s) matching pattern")
    
    # Load and combine all matching files
    dfs = []
    for file_path in sorted(matching_files):
        print(f"    Loading: {file_path}")
        df = pd.read_csv(file_path)
        dfs.append(df)
        print(f"      ✓ Loaded {len(df)} reviews")
    
    # Combine all dataframes
    if len(dfs) > 1:
        combined_df = pd.concat(dfs, ignore_index=True)
        print(f"  ✓ Combined {len(dfs)} files into {len(combined_df)} total reviews")
        return combined_df
    else:
        return dfs[0]


def main(data_file: str, config_path: str = 'config.yaml'):
    """
    Run complete analysis pipeline
    
    Args:
        data_file: Path to input CSV file or wildcard pattern (e.g., 'data/raw/*.csv')
        config_path: Path to configuration file
    """
    print("="*80)
    print("INSURTECH TEXT MINING: FULL ANALYSIS PIPELINE")
    print("="*80)
    
    # Load config
    config = load_config(config_path)
    
    # 1. Load Data
    print("\n[1/8] Loading data...")
    df = load_data_files(data_file)
    print(f"  ✓ Total loaded: {len(df)} reviews")
    
    # 2. Text Preprocessing
    print("\n[2/8] Text preprocessing...")
    cleaner = TextCleaner(config)
    df = cleaner.clean_dataframe(df)
    print(f"  ✓ Processed {len(df)} reviews")
    
    # 3. AI/Manual Classification
    print("\n[3/8] Classifying claims...")
    classifier = ClaimClassifier(config)
    df = classifier.classify_dataframe(df)
    
    # 4. Feature Extraction
    print("\n[4/8] Extracting features...")
    extractor = FeatureExtractor(config)
    df = extractor.extract_features(df)
    
    # 5. Sentiment Analysis
    print("\n[5/8] Sentiment analysis...")
    analyzer = SentimentAnalyzer(config)
    df = analyzer.analyze_dataframe(df)
    df = analyzer.aspect_based_sentiment(df)
    
    # 6. Topic Modeling
    print("\n[6/8] Topic modeling...")
    modeler = TopicModeler(config)
    modeler.train_lda(df, tokens_column='tokens_clean')
    modeler.print_topics(num_words=10)
    df = modeler.assign_topics_to_documents(df)
    
    # 7. Comparative Analysis
    print("\n[7/8] Comparative analysis...")
    df_comparison = df[df['claim_type'].isin(['ai', 'manual'])]
    comp_analyzer = ComparativeAnalyzer(config)
    results = comp_analyzer.comprehensive_comparison(df_comparison)
    corr_matrix = comp_analyzer.correlation_analysis(df_comparison)
    
    topic_crosstab = modeler.analyze_topics_by_group(df_comparison)
    topic_labels = modeler.label_topics()
    
    # 8. Visualization
    print("\n[8/8] Generating visualizations...")
    viz = Visualizer(config)
    viz.generate_all_plots(df_comparison, corr_matrix, topic_crosstab, topic_labels)
    
    # Save Results
    print("\n" + "="*80)
    print("SAVING RESULTS")
    print("="*80)
    
    # Save processed data
    output_path = Path('data/processed/full_analysis_results.csv')
    df.to_csv(output_path, index=False)
    print(f"✓ Processed data: {output_path}")
    
    # Save comparison results
    comparison_path = Path('output/tables/comparison_results.csv')
    comparison_df = pd.DataFrame(results).T
    comparison_df.to_csv(comparison_path)
    print(f"✓ Comparison results: {comparison_path}")
    
    # Save correlation matrix
    corr_path = Path('output/tables/correlation_matrix.csv')
    corr_matrix.to_csv(corr_path)
    print(f"✓ Correlation matrix: {corr_path}")
    
    # Print Key Findings
    print("\n" + "="*80)
    print("KEY FINDINGS SUMMARY")
    print("="*80)
    
    print("\n1. Sample Size:")
    print(f"   - AI Claims: {(df_comparison['claim_type'] == 'ai').sum()}")
    print(f"   - Manual Claims: {(df_comparison['claim_type'] == 'manual').sum()}")
    
    print("\n2. Sentiment Comparison:")
    ai_sentiment = df_comparison[df_comparison['claim_type'] == 'ai']['sentiment_compound'].mean()
    manual_sentiment = df_comparison[df_comparison['claim_type'] == 'manual']['sentiment_compound'].mean()
    print(f"   - AI: {ai_sentiment:.3f}")
    print(f"   - Manual: {manual_sentiment:.3f}")
    print(f"   - Difference: {ai_sentiment - manual_sentiment:.3f}")
    
    print("\n3. Risk Perception Index:")
    ai_risk = df_comparison[df_comparison['claim_type'] == 'ai']['risk_perception_index'].mean()
    manual_risk = df_comparison[df_comparison['claim_type'] == 'manual']['risk_perception_index'].mean()
    print(f"   - AI: {ai_risk:.3f}")
    print(f"   - Manual: {manual_risk:.3f}")
    print(f"   - Difference: {ai_risk - manual_risk:.3f}")
    
    print("\n4. Statistical Significance:")
    significant_count = 0
    for var, res in results.items():
        if res.get('significant'):
            significant_count += 1
            effect = res.get('effect_size', res.get('cramers_v', 'N/A'))
            print(f"   - {var}: p={res['p_value']:.4f}, effect={effect}")
    
    print(f"\n✓ Found significant differences in {significant_count} variables")
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print(f"\nResults saved in:")
    print(f"  - Processed data: data/processed/")
    print(f"  - Visualizations: output/figures/")
    print(f"  - Statistical tables: output/tables/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Run complete InsurTech text mining analysis'
    )
    parser.add_argument(
        '--data',
        type=str,
        required=True,
        help='Path to input CSV file with review data'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    args = parser.parse_args()
    
    main(args.data, args.config)

