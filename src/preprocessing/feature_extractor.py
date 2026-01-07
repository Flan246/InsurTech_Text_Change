"""Feature extraction for text analysis"""
import pandas as pd
import numpy as np
from typing import List, Dict
import re


class FeatureExtractor:
    """Extract features related to claim transparency and risk perception"""
    
    # Feature keywords
    SPEED_KEYWORDS = {
        'fast': ['fast', 'quick', 'instant', 'immediate', 'rapid', 'swift', 'speedy', 'minutes'],
        'slow': ['slow', 'delay', 'wait', 'weeks', 'months', 'long time', 'forever', 'lengthy']
    }
    
    TRANSPARENCY_KEYWORDS = {
        'positive': ['transparent', 'clear', 'informed', 'explained', 'communication', 
                    'update', 'transparent', 'straightforward', 'upfront'],
        'negative': ['confusing', 'unclear', 'vague', 'no communication', 'no update',
                    'mysterious', 'hidden', 'opaque', 'ambiguous']
    }
    
    SATISFACTION_KEYWORDS = {
        'positive': ['satisfied', 'happy', 'pleased', 'great', 'excellent', 'good', 
                    'fair', 'reasonable', 'smooth'],
        'negative': ['frustrated', 'angry', 'disappointed', 'terrible', 'awful', 
                    'poor', 'unfair', 'denied', 'rejected', 'nightmare']
    }
    
    TRUST_KEYWORDS = {
        'positive': ['trust', 'reliable', 'confident', 'dependable', 'honest', 'credible'],
        'negative': ['doubt', 'suspicious', 'unreliable', 'dishonest', 'scam', 'fraudulent']
    }
    
    UNCERTAINTY_KEYWORDS = [
        'uncertain', 'unsure', 'confused', 'unclear', 'ambiguous', 'vague',
        'mysterious', 'no idea', 'don\'t know', 'not sure', 'arbitrary'
    ]
    
    TIME_COST_KEYWORDS = [
        'wait', 'delay', 'weeks', 'months', 'forever', 'long time', 'slow',
        'lengthy', 'dragged', 'prolonged'
    ]
    
    def __init__(self, config: dict = None):
        """
        Initialize feature extractor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
    
    def extract_features(self, df: pd.DataFrame, 
                        text_column: str = 'review_text_clean') -> pd.DataFrame:
        """
        Extract all features from dataframe
        
        Args:
            df: Input DataFrame
            text_column: Column containing text
            
        Returns:
            DataFrame with added feature columns
        """
        print("Extracting features...")
        
        # Speed features
        df['speed_fast_score'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.SPEED_KEYWORDS['fast'])
        )
        df['speed_slow_score'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.SPEED_KEYWORDS['slow'])
        )
        df['speed_net_score'] = df['speed_fast_score'] - df['speed_slow_score']
        
        # Transparency features
        df['transparency_positive'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.TRANSPARENCY_KEYWORDS['positive'])
        )
        df['transparency_negative'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.TRANSPARENCY_KEYWORDS['negative'])
        )
        df['transparency_score'] = df['transparency_positive'] - df['transparency_negative']
        
        # Satisfaction features
        df['satisfaction_positive'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.SATISFACTION_KEYWORDS['positive'])
        )
        df['satisfaction_negative'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.SATISFACTION_KEYWORDS['negative'])
        )
        df['satisfaction_score'] = df['satisfaction_positive'] - df['satisfaction_negative']
        
        # Trust features
        df['trust_positive'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.TRUST_KEYWORDS['positive'])
        )
        df['trust_negative'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.TRUST_KEYWORDS['negative'])
        )
        df['trust_score'] = df['trust_positive'] - df['trust_negative']
        
        # Risk perception components
        df['uncertainty_score'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.UNCERTAINTY_KEYWORDS)
        )
        df['time_cost_score'] = df[text_column].apply(
            lambda x: self._count_keywords(x, self.TIME_COST_KEYWORDS)
        )
        
        # Calculate risk perception index
        df = self._calculate_risk_perception(df)
        
        # Text length features
        df['text_length'] = df[text_column].str.len()
        df['word_count'] = df[text_column].str.split().str.len()
        
        print(f"✓ Extracted features for {len(df)} reviews")
        
        return df
    
    def _count_keywords(self, text: str, keywords: List[str]) -> int:
        """
        Count keyword occurrences in text
        
        Args:
            text: Input text
            keywords: List of keywords to count
            
        Returns:
            Count of keyword matches
        """
        if not isinstance(text, str):
            return 0
        
        text_lower = text.lower()
        count = sum(1 for keyword in keywords if keyword in text_lower)
        return count
    
    def _calculate_risk_perception(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate risk perception index
        
        Formula: (uncertainty × 0.3) + (negative_intensity × 0.3) + 
                 (time_cost × 0.2) + ((1 - transparency) × 0.2)
        
        Args:
            df: DataFrame with component scores
            
        Returns:
            DataFrame with risk_perception_index added
        """
        # Get weights from config or use defaults
        weights = self.config.get('analysis', {}).get('risk_perception', {}).get('weights', {})
        w_uncertainty = weights.get('uncertainty', 0.3)
        w_negative = weights.get('negative_intensity', 0.3)
        w_time = weights.get('time_cost', 0.2)
        w_transparency = weights.get('transparency', 0.2)
        
        # Normalize scores to 0-1 scale
        df['uncertainty_norm'] = self._normalize_score(df['uncertainty_score'])
        df['negative_intensity'] = self._normalize_score(df['satisfaction_negative'])
        df['time_cost_norm'] = self._normalize_score(df['time_cost_score'])
        df['transparency_norm'] = self._normalize_score(df['transparency_positive'])
        
        # Calculate risk perception index
        df['risk_perception_index'] = (
            df['uncertainty_norm'] * w_uncertainty +
            df['negative_intensity'] * w_negative +
            df['time_cost_norm'] * w_time +
            (1 - df['transparency_norm']) * w_transparency
        )
        
        return df
    
    def _normalize_score(self, series: pd.Series) -> pd.Series:
        """
        Normalize score to 0-1 range using min-max scaling
        
        Args:
            series: Input series
            
        Returns:
            Normalized series
        """
        min_val = series.min()
        max_val = series.max()
        
        if max_val == min_val:
            return pd.Series([0.0] * len(series), index=series.index)
        
        return (series - min_val) / (max_val - min_val)
    
    def get_feature_summary(self, df: pd.DataFrame) -> Dict:
        """
        Get summary statistics for extracted features
        
        Args:
            df: DataFrame with features
            
        Returns:
            Dictionary of summary statistics
        """
        feature_cols = [
            'speed_net_score', 'transparency_score', 'satisfaction_score',
            'trust_score', 'uncertainty_score', 'time_cost_score',
            'risk_perception_index'
        ]
        
        summary = {}
        for col in feature_cols:
            if col in df.columns:
                summary[col] = {
                    'mean': df[col].mean(),
                    'median': df[col].median(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max()
                }
        
        return summary
    
    def compare_groups(self, df: pd.DataFrame, group_column: str = 'claim_type') -> pd.DataFrame:
        """
        Compare features between groups (e.g., AI vs Manual)
        
        Args:
            df: DataFrame with features and groups
            group_column: Column defining groups
            
        Returns:
            DataFrame with comparison statistics
        """
        feature_cols = [
            'speed_net_score', 'transparency_score', 'satisfaction_score',
            'trust_score', 'uncertainty_score', 'time_cost_score',
            'risk_perception_index', 'rating'
        ]
        
        # Calculate group means
        comparison = df.groupby(group_column)[feature_cols].agg(['mean', 'std', 'count'])
        
        return comparison


if __name__ == "__main__":
    # Test feature extraction
    sample_data = {
        'review_text_clean': [
            "the ai process was fast and transparent i was very satisfied",
            "waited weeks for an adjuster very slow and confusing process",
            "instant approval through the app great experience",
            "unclear lengthy process with no updates very frustrating"
        ],
        'claim_type': ['ai', 'manual', 'ai', 'manual']
    }
    
    df = pd.DataFrame(sample_data)
    
    extractor = FeatureExtractor()
    df_features = extractor.extract_features(df)
    
    print("\nExtracted Features:")
    print(df_features[['claim_type', 'speed_net_score', 'transparency_score', 
                       'satisfaction_score', 'risk_perception_index']])
    
    print("\nFeature Summary:")
    summary = extractor.get_feature_summary(df_features)
    for feature, stats in summary.items():
        print(f"\n{feature}:")
        for stat, value in stats.items():
            print(f"  {stat}: {value:.3f}")
    
    print("\nGroup Comparison:")
    comparison = extractor.compare_groups(df_features)
    print(comparison)

