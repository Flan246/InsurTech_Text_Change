"""Text cleaning and preprocessing utilities"""
import re
import pandas as pd
import numpy as np
from typing import List, Tuple
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from textblob import TextBlob


class TextCleaner:
    """Clean and preprocess text data"""
    
    def __init__(self, config: dict = None):
        """
        Initialize text cleaner
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.min_length = self.config.get('preprocessing', {}).get('min_review_length', 20)
        self.max_length = self.config.get('preprocessing', {}).get('max_review_length', 5000)
        self.duplicate_threshold = self.config.get('preprocessing', {}).get('duplicate_threshold', 0.95)
        
        # Initialize NLP tools
        self._download_nltk_data()
        self.stop_words = set(stopwords.words('english'))
        
        # Add custom stopwords from config
        additional_stops = self.config.get('preprocessing', {}).get('stopwords', {}).get('additional', [])
        self.stop_words.update(additional_stops)
        
        self.lemmatizer = WordNetLemmatizer()
    
    def _download_nltk_data(self):
        """Download required NLTK data"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
        
        try:
            nltk.data.find('corpora/wordnet')
        except LookupError:
            nltk.download('wordnet', quiet=True)
        
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger', quiet=True)
    
    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean entire dataframe of reviews
        
        Args:
            df: Input DataFrame with 'review_text' column
            
        Returns:
            Cleaned DataFrame
        """
        print("Cleaning text data...")
        print(f"Initial records: {len(df)}")
        
        # 1. Basic cleaning
        df['review_text_clean'] = df['review_text'].apply(self.clean_text)
        
        # 2. Filter by length
        df = df[df['review_text_clean'].str.len() >= self.min_length]
        df = df[df['review_text_clean'].str.len() <= self.max_length]
        print(f"After length filter: {len(df)}")
        
        # 3. Remove duplicates
        if self.config.get('preprocessing', {}).get('remove_duplicates', True):
            df = self.remove_duplicates(df)
            print(f"After deduplication: {len(df)}")
        
        # 4. Fix spelling (optional, can be slow)
        # df['review_text_clean'] = df['review_text_clean'].apply(self.fix_spelling)
        
        # 5. Create tokenized and lemmatized versions
        df['tokens'] = df['review_text_clean'].apply(self.tokenize)
        df['tokens_clean'] = df['tokens'].apply(self.remove_stopwords)
        df['lemmatized'] = df['tokens_clean'].apply(self.lemmatize_tokens)
        
        print(f"Final records: {len(df)}")
        
        return df
    
    def clean_text(self, text: str) -> str:
        """
        Clean individual text
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Remove HTML tags
        text = re.sub(r'<.*?>', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^a-zA-Z0-9\s.,!?\-]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove numbers (optional)
        # text = re.sub(r'\d+', '', text)
        
        return text.strip()
    
    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text
        
        Args:
            text: Input text
            
        Returns:
            List of tokens
        """
        try:
            tokens = word_tokenize(text)
            return [token for token in tokens if len(token) > 1]
        except:
            return text.split()
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """
        Remove stopwords from tokens
        
        Args:
            tokens: List of tokens
            
        Returns:
            Filtered tokens
        """
        return [token for token in tokens if token.lower() not in self.stop_words]
    
    def lemmatize_tokens(self, tokens: List[str]) -> List[str]:
        """
        Lemmatize tokens
        
        Args:
            tokens: List of tokens
            
        Returns:
            Lemmatized tokens
        """
        return [self.lemmatizer.lemmatize(token) for token in tokens]
    
    def fix_spelling(self, text: str) -> str:
        """
        Fix spelling errors (can be slow for large datasets)
        
        Args:
            text: Input text
            
        Returns:
            Text with corrected spelling
        """
        try:
            return str(TextBlob(text).correct())
        except:
            return text
    
    def remove_duplicates(self, df: pd.DataFrame, 
                         text_column: str = 'review_text_clean') -> pd.DataFrame:
        """
        Remove duplicate reviews based on text similarity
        
        Args:
            df: Input DataFrame
            text_column: Column to check for duplicates
            
        Returns:
            DataFrame with duplicates removed
        """
        print("  Removing duplicates...")
        
        # First, remove exact duplicates
        before = len(df)
        df = df.drop_duplicates(subset=[text_column])
        after = len(df)
        print(f"    Removed {before - after} exact duplicates")
        
        # Then, remove near-duplicates (optional, can be slow)
        # This would use similarity metrics like Jaccard or cosine similarity
        # Skipping for now due to computational cost
        
        return df
    
    def calculate_text_statistics(self, df: pd.DataFrame) -> dict:
        """
        Calculate text statistics
        
        Args:
            df: DataFrame with cleaned text
            
        Returns:
            Dictionary of statistics
        """
        stats = {
            'total_reviews': len(df),
            'avg_length': df['review_text_clean'].str.len().mean(),
            'median_length': df['review_text_clean'].str.len().median(),
            'avg_tokens': df['tokens'].str.len().mean(),
            'total_tokens': df['tokens'].str.len().sum(),
            'unique_tokens': len(set(token for tokens in df['tokens'] for token in tokens))
        }
        
        return stats


def preprocess_main(input_path: str, output_path: str, config_path: str = 'config.yaml'):
    """
    Main preprocessing function
    
    Args:
        input_path: Path to input CSV
        output_path: Path to output CSV
        config_path: Path to config file
    """
    import yaml
    
    # Load config
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Load data
    print(f"Loading data from {input_path}...")
    df = pd.read_csv(input_path)
    
    # Clean data
    cleaner = TextCleaner(config)
    df_clean = cleaner.clean_dataframe(df)
    
    # Calculate statistics
    print("\nText Statistics:")
    stats = cleaner.calculate_text_statistics(df_clean)
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Save cleaned data
    print(f"\nSaving cleaned data to {output_path}...")
    df_clean.to_csv(output_path, index=False, encoding='utf-8')
    print("Done!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Clean and preprocess text data')
    parser.add_argument('--input', type=str, required=True, help='Input CSV file')
    parser.add_argument('--output', type=str, required=True, help='Output CSV file')
    parser.add_argument('--config', type=str, default='config.yaml', help='Config file')
    
    args = parser.parse_args()
    
    preprocess_main(args.input, args.output, args.config)

