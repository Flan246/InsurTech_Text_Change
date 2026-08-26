"""Standalone script to run visualizations from processed data"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import yaml

sys.path.append('src')

from visualization.plots import Visualizer
from analysis.topic_modeling import TopicModeler
from analysis.comparative_analysis import ComparativeAnalyzer


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration file"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def main(data_file: str, config_path: str = 'config.yaml'):
    """
    Generate visualizations from processed data
    
    Args:
        data_file: Path to processed CSV file (e.g., 'data/processed/full_analysis_results.csv' or 'data/processed/processed_data.csv')
        config_path: Path to configuration file
    """
    print("="*80)
    print("INSURTECH TEXT MINING: VISUALIZATION")
    print("="*80)
    
    # Load config
    config = load_config(config_path)
    
    # Load processed data
    print(f"\n[1/4] Loading data from: {data_file}")
    if not Path(data_file).exists():
        print(f"ERROR: File not found: {data_file}")
        print("\nAvailable options:")
        print("  - Run full analysis first: python run_analysis.py --data 'data/raw/*.csv'")
        print("  - Use processed data: python run_visualization.py --data 'data/processed/processed_data.csv'")
        return
    
    df = pd.read_csv(data_file)
    print(f"  ✓ Loaded {len(df):,} records")
    
    # Filter for comparison (AI vs Manual)
    if 'claim_type' in df.columns:
        df_comparison = df[df['claim_type'].isin(['ai', 'manual'])].copy()
        print(f"  ✓ Filtered to {len(df_comparison):,} records (AI vs Manual)")
    else:
        df_comparison = df
        print("  ⚠ Warning: 'claim_type' column not found, using all data")
    
    # Check required columns
    required_cols = ['sentiment_compound', 'rating']
    missing_cols = [col for col in required_cols if col not in df_comparison.columns]
    if missing_cols:
        print(f"  ⚠ Warning: Missing columns: {missing_cols}")
        print("    Some visualizations may not work correctly.")
        print("    Consider running full analysis first: python run_analysis.py --data 'data/raw/*.csv'")
    
    # 2. Topic Modeling (if topics not already assigned)
    print("\n[2/4] Checking topic modeling...")
    if 'dominant_topic' not in df_comparison.columns and 'tokens_clean' in df_comparison.columns:
        print("  Training topic model...")
        modeler = TopicModeler(config)
        modeler.train_lda(df_comparison, tokens_column='tokens_clean')
        modeler.print_topics(num_words=10)
        df_comparison = modeler.assign_topics_to_documents(df_comparison)
        topic_crosstab = modeler.analyze_topics_by_group(df_comparison)
        topic_labels = modeler.label_topics()
        print("  ✓ Topic modeling complete")
    elif 'dominant_topic' in df_comparison.columns:
        print("  ✓ Topics already assigned, using existing topics")
        modeler = TopicModeler(config)
        topic_crosstab = modeler.analyze_topics_by_group(df_comparison) if 'claim_type' in df_comparison.columns else None
        topic_labels = modeler.label_topics() if hasattr(modeler, 'label_topics') else None
    else:
        print("  ⚠ No tokens column found, skipping topic analysis")
        topic_crosstab = None
        topic_labels = None
    
    # 3. Correlation Analysis (if not already done)
    print("\n[3/4] Computing correlations...")
    comp_analyzer = ComparativeAnalyzer(config)
    corr_matrix = comp_analyzer.correlation_analysis(df_comparison)
    print("  ✓ Correlation analysis complete")
    
    # 4. Generate Visualizations
    print("\n[4/4] Generating visualizations...")
    viz = Visualizer(config)
    viz.generate_all_plots(df_comparison, corr_matrix, topic_crosstab, topic_labels)
    
    print("\n" + "="*80)
    print("VISUALIZATION COMPLETE!")
    print("="*80)
    print(f"\nVisualizations saved to: output/figures/")
    print(f"\nGenerated plots:")
    output_dir = Path(config.get('storage', {}).get('output_path', 'output/figures'))
    figure_files = list(output_dir.glob('*.png'))
    for fig_file in sorted(figure_files):
        print(f"  - {fig_file.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Generate visualizations from processed insurance review data'
    )
    parser.add_argument(
        '--data',
        type=str,
        required=True,
        help='Path to processed CSV file (e.g., "data/processed/full_analysis_results.csv" or "data/processed/processed_data.csv")'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    args = parser.parse_args()
    
    main(args.data, args.config)
