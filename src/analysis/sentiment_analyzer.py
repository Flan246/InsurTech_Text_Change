"""Sentiment analysis using VADER and other methods"""
import pandas as pd
import numpy as np
from typing import Dict, List
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob


class SentimentAnalyzer:
    """Analyze sentiment of insurance reviews"""
    
    def __init__(self, config: dict = None):
        """
        Initialize sentiment analyzer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.method = self.config.get('analysis', {}).get('sentiment', {}).get('method', 'vader')
        
        # Initialize VADER
        self.vader = SentimentIntensityAnalyzer()
        
        # Custom insurance domain lexicon additions
        self._add_custom_lexicon()
    
    def _add_custom_lexicon(self):
        """Add insurance-specific words to VADER lexicon"""
        # Positive words
        self.vader.lexicon.update({
            'approved': 2.5,
            'settled': 2.0,
            'reimbursed': 2.0,
            'instant': 1.5,
            'transparent': 2.0,
            'smooth': 1.5
        })
        
        # Negative words
        self.vader.lexicon.update({
            'denied': -3.0,
            'rejected': -2.5,
            'delay': -1.5,
            'confusing': -1.5,
            'nightmare': -3.0,
            'scam': -3.5
        })
    
    def analyze_dataframe(self, df: pd.DataFrame,
                         text_column: str = 'review_text_clean') -> pd.DataFrame:
        """
        Analyze sentiment for entire dataframe
        
        Args:
            df: Input DataFrame
            text_column: Column containing text
            
        Returns:
            DataFrame with sentiment scores added
        """
        print(f"Analyzing sentiment using {self.method.upper()}...")
        
        if self.method == 'vader':
            sentiment_scores = df[text_column].apply(self._vader_sentiment)
            df['sentiment_compound'] = sentiment_scores.apply(lambda x: x['compound'])
            df['sentiment_positive'] = sentiment_scores.apply(lambda x: x['pos'])
            df['sentiment_negative'] = sentiment_scores.apply(lambda x: x['neg'])
            df['sentiment_neutral'] = sentiment_scores.apply(lambda x: x['neu'])
        
        elif self.method == 'textblob':
            sentiment_scores = df[text_column].apply(self._textblob_sentiment)
            df['sentiment_polarity'] = sentiment_scores.apply(lambda x: x['polarity'])
            df['sentiment_subjectivity'] = sentiment_scores.apply(lambda x: x['subjectivity'])
        
        # Classify sentiment
        df['sentiment_label'] = self._classify_sentiment(df)
        
        print(f"✓ Sentiment analysis complete")
        print("\nSentiment distribution:")
        print(df['sentiment_label'].value_counts())
        
        return df
    
    def _vader_sentiment(self, text: str) -> Dict[str, float]:
        """
        Get VADER sentiment scores
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with sentiment scores
        """
        if not isinstance(text, str) or not text:
            return {'compound': 0.0, 'pos': 0.0, 'neg': 0.0, 'neu': 1.0}
        
        return self.vader.polarity_scores(text)
    
    def _textblob_sentiment(self, text: str) -> Dict[str, float]:
        """
        Get TextBlob sentiment scores
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with polarity and subjectivity
        """
        if not isinstance(text, str) or not text:
            return {'polarity': 0.0, 'subjectivity': 0.0}
        
        blob = TextBlob(text)
        return {
            'polarity': blob.sentiment.polarity,
            'subjectivity': blob.sentiment.subjectivity
        }
    
    def _classify_sentiment(self, df: pd.DataFrame) -> pd.Series:
        """
        Classify sentiment as positive, negative, or neutral
        
        Args:
            df: DataFrame with sentiment scores
            
        Returns:
            Series with sentiment labels
        """
        if 'sentiment_compound' in df.columns:
            # VADER classification
            return df['sentiment_compound'].apply(
                lambda x: 'positive' if x >= 0.05 else ('negative' if x <= -0.05 else 'neutral')
            )
        elif 'sentiment_polarity' in df.columns:
            # TextBlob classification
            return df['sentiment_polarity'].apply(
                lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
            )
        else:
            return pd.Series(['neutral'] * len(df))
    
    def aspect_based_sentiment(self, df: pd.DataFrame,
                              text_column: str = 'review_text_clean') -> pd.DataFrame:
        """
        Perform aspect-based sentiment analysis
        
        Analyzes sentiment towards specific aspects: speed, transparency, etc.
        
        Args:
            df: Input DataFrame
            text_column: Column containing text
            
        Returns:
            DataFrame with aspect sentiment scores
        """
        print("Performing aspect-based sentiment analysis...")
        
        aspects = self.config.get('analysis', {}).get('sentiment', {}).get('aspect_categories', [
            'speed', 'transparency', 'satisfaction', 'trust'
        ])
        
        for aspect in aspects:
            df[f'{aspect}_sentiment'] = df[text_column].apply(
                lambda x: self._analyze_aspect(x, aspect)
            )
        
        print(f"✓ Analyzed {len(aspects)} aspects")
        
        return df
    
    def _analyze_aspect(self, text: str, aspect: str) -> float:
        """
        Analyze sentiment towards a specific aspect
        
        Args:
            text: Review text
            aspect: Aspect to analyze
            
        Returns:
            Sentiment score for aspect
        """
        if not isinstance(text, str):
            return 0.0
        
        # Define aspect keywords
        aspect_keywords = {
            'speed': ['fast', 'quick', 'slow', 'instant', 'delay', 'wait'],
            'transparency': ['clear', 'transparent', 'confusing', 'unclear', 'communication'],
            'satisfaction': ['satisfied', 'happy', 'frustrated', 'disappointed', 'pleased'],
            'trust': ['trust', 'reliable', 'doubt', 'suspicious', 'honest']
        }
        
        keywords = aspect_keywords.get(aspect, [])
        
        # Extract sentences containing aspect keywords
        sentences = text.split('.')
        relevant_sentences = [s for s in sentences if any(kw in s.lower() for kw in keywords)]
        
        if not relevant_sentences:
            return 0.0
        
        # Calculate average sentiment of relevant sentences
        sentiments = [self._vader_sentiment(s)['compound'] for s in relevant_sentences]
        return np.mean(sentiments) if sentiments else 0.0
    
    def compare_sentiment_by_group(self, df: pd.DataFrame,
                                  group_column: str = 'claim_type') -> pd.DataFrame:
        """
        Compare sentiment scores between groups
        
        Args:
            df: DataFrame with sentiment and group columns
            group_column: Column defining groups
            
        Returns:
            DataFrame with sentiment comparison
        """
        sentiment_cols = [col for col in df.columns if 'sentiment' in col and col != 'sentiment_label']
        
        comparison = df.groupby(group_column)[sentiment_cols + ['rating']].agg(['mean', 'std', 'count'])
        
        return comparison
    
    def get_sentiment_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Get sentiment statistics
        
        Args:
            df: DataFrame with sentiment scores
            
        Returns:
            Dictionary of statistics
        """
        stats = {}
        
        if 'sentiment_compound' in df.columns:
            stats['overall'] = {
                'mean': df['sentiment_compound'].mean(),
                'median': df['sentiment_compound'].median(),
                'std': df['sentiment_compound'].std(),
                'positive_pct': (df['sentiment_label'] == 'positive').sum() / len(df) * 100,
                'negative_pct': (df['sentiment_label'] == 'negative').sum() / len(df) * 100,
                'neutral_pct': (df['sentiment_label'] == 'neutral').sum() / len(df) * 100
            }
        
        # Group statistics if claim_type exists
        if 'claim_type' in df.columns:
            for claim_type in df['claim_type'].unique():
                df_sub = df[df['claim_type'] == claim_type]
                stats[claim_type] = {
                    'mean': df_sub['sentiment_compound'].mean() if 'sentiment_compound' in df_sub else 0,
                    'count': len(df_sub),
                    'positive_pct': (df_sub['sentiment_label'] == 'positive').sum() / len(df_sub) * 100 if len(df_sub) > 0 else 0
                }
        
        return stats


if __name__ == "__main__":
    # Test sentiment analyzer
    sample_data = {
        'review_text_clean': [
            "the ai claim process was incredibly fast and transparent i am very satisfied",
            "waited weeks for an adjuster the process was slow and confusing i am frustrated",
            "instant approval through the app this is amazing great experience",
            "my claim was denied without explanation this is a nightmare terrible service"
        ],
        'claim_type': ['ai', 'manual', 'ai', 'manual']
    }
    
    df = pd.DataFrame(sample_data)
    
    analyzer = SentimentAnalyzer()
    df_sentiment = analyzer.analyze_dataframe(df)
    
    print("\nSentiment Scores:")
    print(df_sentiment[['claim_type', 'sentiment_compound', 'sentiment_label']])
    
    print("\nSentiment Statistics:")
    stats = analyzer.get_sentiment_statistics(df_sentiment)
    for key, value in stats.items():
        print(f"\n{key}:")
        for k, v in value.items():
            print(f"  {k}: {v:.3f}" if isinstance(v, float) else f"  {k}: {v}")
    
    # Aspect-based sentiment
    df_aspect = analyzer.aspect_based_sentiment(df_sentiment)
    print("\nAspect-based Sentiment:")
    aspect_cols = [col for col in df_aspect.columns if '_sentiment' in col and col != 'sentiment_compound']
    print(df_aspect[['claim_type'] + aspect_cols])

