"""Visualization functions for analysis results"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


class Visualizer:
    """Create visualizations for insurance text mining analysis"""
    
    def __init__(self, config: dict = None, output_dir: str = 'output/figures'):
        """
        Initialize visualizer
        
        Args:
            config: Configuration dictionary
            output_dir: Directory to save figures
        """
        self.config = config or {}
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        style = self.config.get('visualization', {}).get('style', 'seaborn')
        sns.set_style(style)
        
        palette = self.config.get('visualization', {}).get('color_palette', 'Set2')
        self.colors = sns.color_palette(palette)
        
        self.dpi = self.config.get('visualization', {}).get('figure_dpi', 300)
        self.format = self.config.get('visualization', {}).get('save_format', 'png')
    
    def plot_sentiment_comparison(self, df: pd.DataFrame,
                                 group_column: str = 'claim_type',
                                 sentiment_column: str = 'sentiment_compound',
                                 save_name: str = '01_sentiment_comparison') -> plt.Figure:
        """
        Create sentiment comparison plot (boxplot + violin plot)
        
        Args:
            df: Input DataFrame
            group_column: Column defining groups
            sentiment_column: Sentiment score column
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Boxplot
        sns.boxplot(data=df, x=group_column, y=sentiment_column, ax=axes[0])
        axes[0].set_title('Sentiment Score Distribution (Boxplot)', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Claim Type', fontsize=12)
        axes[0].set_ylabel('Sentiment Score', fontsize=12)
        
        # Violin plot
        sns.violinplot(data=df, x=group_column, y=sentiment_column, ax=axes[1])
        axes[1].set_title('Sentiment Score Distribution (Violin)', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Claim Type', fontsize=12)
        axes[1].set_ylabel('Sentiment Score', fontsize=12)
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_wordclouds(self, df: pd.DataFrame,
                       text_column: str = 'review_text_clean',
                       group_column: str = 'claim_type',
                       save_name: str = '02_wordclouds') -> plt.Figure:
        """
        Create word clouds for different groups
        
        Args:
            df: Input DataFrame
            text_column: Column containing text
            group_column: Column defining groups
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        groups = df[group_column].unique()
        n_groups = len(groups)
        
        fig, axes = plt.subplots(1, n_groups, figsize=(7*n_groups, 6))
        if n_groups == 1:
            axes = [axes]
        
        for idx, group in enumerate(groups):
            # Get text for this group
            text = ' '.join(df[df[group_column] == group][text_column].astype(str))
            
            # Generate word cloud
            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='white',
                colormap='viridis',
                max_words=100,
                relative_scaling=0.5
            ).generate(text)
            
            # Plot
            axes[idx].imshow(wordcloud, interpolation='bilinear')
            axes[idx].set_title(f'{group.upper()} Claims', fontsize=14, fontweight='bold')
            axes[idx].axis('off')
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_topic_heatmap(self, crosstab: pd.DataFrame,
                          topic_labels: Dict[int, str] = None,
                          save_name: str = '03_topic_heatmap') -> plt.Figure:
        """
        Create heatmap showing topic distribution across groups
        
        Args:
            crosstab: Cross-tabulation of groups and topics
            topic_labels: Dictionary mapping topic IDs to labels
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Rename columns if labels provided
        if topic_labels:
            crosstab.columns = [topic_labels.get(col, f"Topic {col}") 
                              for col in crosstab.columns]
        
        # Create heatmap
        sns.heatmap(crosstab, annot=True, fmt='.1f', cmap='YlOrRd',
                   ax=ax, cbar_kws={'label': 'Percentage (%)'})
        
        ax.set_title('Topic Distribution by Claim Type', fontsize=14, fontweight='bold')
        ax.set_xlabel('Topic', fontsize=12)
        ax.set_ylabel('Claim Type', fontsize=12)
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_risk_perception_comparison(self, df: pd.DataFrame,
                                      group_column: str = 'claim_type',
                                      save_name: str = '04_risk_perception') -> plt.Figure:
        """
        Create risk perception comparison plot
        
        Args:
            df: Input DataFrame
            group_column: Column defining groups
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Risk perception index comparison
        sns.barplot(data=df, x=group_column, y='risk_perception_index', 
                   ax=axes[0], ci=95)
        axes[0].set_title('Risk Perception Index by Claim Type', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Claim Type', fontsize=12)
        axes[0].set_ylabel('Risk Perception Index', fontsize=12)
        
        # Components breakdown
        components = ['uncertainty_norm', 'negative_intensity', 
                     'time_cost_norm', 'transparency_norm']
        component_labels = ['Uncertainty', 'Negative Intensity', 
                          'Time Cost', 'Low Transparency']
        
        # Prepare data for stacked bar chart
        groups = df[group_column].unique()
        comp_data = {}
        for comp in components:
            if comp in df.columns:
                comp_data[comp] = [df[df[group_column]==g][comp].mean() for g in groups]
        
        x = np.arange(len(groups))
        width = 0.6
        bottom = np.zeros(len(groups))
        
        for idx, (comp, values) in enumerate(comp_data.items()):
            axes[1].bar(x, values, width, label=component_labels[idx], 
                       bottom=bottom, color=self.colors[idx])
            bottom += values
        
        axes[1].set_title('Risk Perception Components', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Claim Type', fontsize=12)
        axes[1].set_ylabel('Normalized Score', fontsize=12)
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(groups)
        axes[1].legend()
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_feature_comparison(self, df: pd.DataFrame,
                              group_column: str = 'claim_type',
                              save_name: str = '05_feature_comparison') -> plt.Figure:
        """
        Create radar chart comparing features between groups
        
        Args:
            df: Input DataFrame
            group_column: Column defining groups
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        features = ['speed_net_score', 'transparency_score', 
                   'satisfaction_score', 'trust_score']
        feature_labels = ['Speed', 'Transparency', 'Satisfaction', 'Trust']
        
        # Filter to existing features
        features = [f for f in features if f in df.columns]
        feature_labels = [feature_labels[i] for i, f in enumerate(['speed_net_score', 'transparency_score', 'satisfaction_score', 'trust_score']) if f in features]
        
        if not features:
            print("No features available for comparison")
            return None
        
        # Calculate means for each group
        groups = df[group_column].unique()
        
        fig = go.Figure()
        
        for group in groups:
            values = [df[df[group_column]==group][f].mean() for f in features]
            
            # Normalize to 0-1 for radar chart
            values_norm = [(v - df[f].min()) / (df[f].max() - df[f].min()) 
                          if df[f].max() != df[f].min() else 0.5 
                          for v, f in zip(values, features)]
            
            fig.add_trace(go.Scatterpolar(
                r=values_norm + [values_norm[0]],  # Close the polygon
                theta=feature_labels + [feature_labels[0]],
                fill='toself',
                name=group.upper()
            ))
        
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
            showlegend=True,
            title='Feature Comparison: AI vs Manual Claims',
            font=dict(size=12)
        )
        
        # Save
        save_path = self.output_dir / f"{save_name}.html"
        fig.write_html(str(save_path))
        print(f"✓ Saved: {save_path}")
        
        # Also save as static image (if kaleido is available)
        try:
            save_path_png = self.output_dir / f"{save_name}.{self.format}"
            fig.write_image(str(save_path_png), width=800, height=600)
            print(f"✓ Saved: {save_path_png}")
        except ValueError as e:
            if 'kaleido' in str(e).lower():
                print(f"  ⚠ Warning: PNG export skipped (kaleido not installed). HTML saved: {save_path}")
                print(f"  💡 Install with: pip install kaleido")
            else:
                raise
        
        return fig
    
    def plot_correlation_matrix(self, corr_matrix: pd.DataFrame,
                               save_name: str = '06_correlation_matrix') -> plt.Figure:
        """
        Create correlation matrix heatmap
        
        Args:
            corr_matrix: Correlation matrix
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Create mask for upper triangle
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        # Create heatmap
        sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f',
                   cmap='coolwarm', center=0, square=True,
                   linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax)
        
        ax.set_title('Correlation Matrix of Key Variables', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_rating_distribution(self, df: pd.DataFrame,
                                group_column: str = 'claim_type',
                                save_name: str = '07_rating_distribution') -> plt.Figure:
        """
        Create rating distribution plot
        
        Args:
            df: Input DataFrame
            group_column: Column defining groups
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Histogram
        for group in df[group_column].unique():
            data = df[df[group_column]==group]['rating']
            axes[0].hist(data, alpha=0.6, label=group.upper(), bins=10)
        
        axes[0].set_title('Rating Distribution', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Rating', fontsize=12)
        axes[0].set_ylabel('Frequency', fontsize=12)
        axes[0].legend()
        
        # Bar chart of average ratings
        avg_ratings = df.groupby(group_column)['rating'].agg(['mean', 'std']).reset_index()
        axes[1].bar(avg_ratings[group_column], avg_ratings['mean'], 
                   yerr=avg_ratings['std'], capsize=5, alpha=0.7)
        axes[1].set_title('Average Rating by Claim Type', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Claim Type', fontsize=12)
        axes[1].set_ylabel('Average Rating', fontsize=12)
        axes[1].set_ylim([0, 5])
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def plot_time_series(self, df: pd.DataFrame,
                        date_column: str = 'date',
                        value_column: str = 'sentiment_compound',
                        group_column: str = 'claim_type',
                        save_name: str = '08_time_series') -> plt.Figure:
        """
        Create time series plot
        
        Args:
            df: Input DataFrame
            date_column: Column with dates
            value_column: Column with values to plot
            group_column: Column defining groups
            save_name: Filename to save plot
            
        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Convert date to datetime
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Plot for each group
        for group in df[group_column].unique():
            group_data = df[df[group_column]==group]
            
            # Aggregate by month
            monthly = group_data.set_index(date_column).resample('M')[value_column].mean()
            
            ax.plot(monthly.index, monthly.values, marker='o', label=group.upper())
        
        ax.set_title(f'{value_column.replace("_", " ").title()} Over Time', 
                    fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel(value_column.replace('_', ' ').title(), fontsize=12)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save
        save_path = self.output_dir / f"{save_name}.{self.format}"
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        print(f"✓ Saved: {save_path}")
        
        return fig
    
    def generate_all_plots(self, df: pd.DataFrame, 
                          corr_matrix: pd.DataFrame = None,
                          topic_crosstab: pd.DataFrame = None,
                          topic_labels: Dict = None):
        """
        Generate all plots for the analysis
        
        Args:
            df: Main DataFrame with all features
            corr_matrix: Correlation matrix (optional)
            topic_crosstab: Topic cross-tabulation (optional)
            topic_labels: Topic labels (optional)
        """
        print("\n" + "="*60)
        print("GENERATING ALL VISUALIZATIONS")
        print("="*60 + "\n")
        
        # 1. Sentiment comparison
        self.plot_sentiment_comparison(df)
        
        # 2. Word clouds
        self.plot_wordclouds(df)
        
        # 3. Topic heatmap
        if topic_crosstab is not None:
            self.plot_topic_heatmap(topic_crosstab, topic_labels)
        
        # 4. Risk perception
        if 'risk_perception_index' in df.columns:
            self.plot_risk_perception_comparison(df)
        
        # 5. Feature comparison
        self.plot_feature_comparison(df)
        
        # 6. Correlation matrix
        if corr_matrix is not None:
            self.plot_correlation_matrix(corr_matrix)
        
        # 7. Rating distribution
        if 'rating' in df.columns:
            self.plot_rating_distribution(df)
        
        # 8. Time series
        if 'date' in df.columns:
            try:
                self.plot_time_series(df)
            except:
                print("  ⚠ Skipped time series plot (insufficient date data)")
        
        print("\n" + "="*60)
        print(f"✓ All plots saved to: {self.output_dir}")
        print("="*60 + "\n")


if __name__ == "__main__":
    # Test visualizer with sample data
    np.random.seed(42)
    
    sample_data = {
        'claim_type': ['ai'] * 50 + ['manual'] * 50,
        'rating': np.concatenate([np.random.normal(4.2, 0.8, 50), np.random.normal(3.5, 1.0, 50)]),
        'sentiment_compound': np.concatenate([np.random.normal(0.5, 0.3, 50), np.random.normal(0.1, 0.4, 50)]),
        'risk_perception_index': np.concatenate([np.random.normal(0.3, 0.15, 50), np.random.normal(0.6, 0.2, 50)]),
        'review_text_clean': ['ai fast claim approved instant'] * 50 + ['manual slow adjuster wait weeks'] * 50,
        'date': pd.date_range('2023-01-01', periods=100, freq='D')
    }
    
    df = pd.DataFrame(sample_data)
    
    viz = Visualizer()
    viz.plot_sentiment_comparison(df)
    viz.plot_rating_distribution(df)
    
    print("\nTest visualizations created successfully!")

