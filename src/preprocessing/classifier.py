"""Classifier for AI vs Manual claims"""
import pandas as pd
import numpy as np
from typing import List, Tuple, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib
import re


class ClaimClassifier:
    """Classify reviews as AI-related or Manual-related claims"""
    
    # Keywords for rule-based classification (Enhanced for better AI detection)
    AI_KEYWORDS = [
        r'\bai\b', r'\bapp\b', r'automated', r'algorithm', r'instant',
        r'digital', r'online', r'photo claim', r'artificial intelligence',
        r'machine learning', r'\bbot\b', r'automatic', r'real.?time',
        r'self.?service', r'upload photo', r'mobile app', r'scan',
        r'minutes', r'immediately', r'quick', r'fast process',
        # Enhanced AI keywords
        r'chatbot', r'virtual assistant', r'instant approval', r'in seconds',
        r'photo estimate', r'upload.{0,20}photo', r'snap.{0,10}picture',
        r'ai.?powered', r'tech.?enabled', r'digital.?claim',
        r'no.?adjuster', r'without.{0,10}human', r'fully.?automated',
        r'within minutes', r'same.?day', r'instantly', r'no.?wait'
    ]
    
    MANUAL_KEYWORDS = [
        r'adjuster', r'inspector', r'human', r'person', r'agent',
        r'representative', r'manual', r'slow', r'wait', r'weeks',
        r'months', r'call', r'phone', r'paperwork', r'forms',
        r'traditional', r'old.?fashioned', r'lengthy', r'bureaucratic',
        # Enhanced manual keywords
        r'physical.?inspection', r'in.?person', r'came.?out', r'sent.?someone',
        r'waiting.{0,20}adjuster', r'scheduled.{0,20}inspection',
        r'never.{0,20}call', r'hard.?to.?reach', r'no.?response'
    ]
    
    def __init__(self, config: dict = None):
        """
        Initialize classifier
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.vectorizer = None
        self.model = None
        self.use_ml = False
    
    def classify_rule_based(self, text: str) -> str:
        """
        Classify text using rule-based approach (Enhanced with company heuristics)
        
        Args:
            text: Review text
            
        Returns:
            'ai', 'manual', or 'unknown'
        """
        text_lower = text.lower()
        
        # Count matches for each category
        ai_matches = sum(1 for pattern in self.AI_KEYWORDS 
                        if re.search(pattern, text_lower))
        manual_matches = sum(1 for pattern in self.MANUAL_KEYWORDS 
                           if re.search(pattern, text_lower))
        
        # Company-based heuristics (tech companies more likely to use AI)
        tech_companies = ['lemonade', 'root', 'metromile', 'hippo', 'next insurance']
        is_tech_company = any(company in text_lower for company in tech_companies)
        
        # Adjust classification logic
        if ai_matches >= 2:  # Strong AI signal (2+ keywords)
            return 'ai'
        elif manual_matches >= 2:  # Strong manual signal (2+ keywords)
            return 'manual'
        elif ai_matches > manual_matches:
            return 'ai'
        elif manual_matches > ai_matches:
            return 'manual'
        elif is_tech_company:
            # If no clear signal but it's a tech company, lean towards AI
            return 'ai'
        else:
            return 'unknown'
    
    def classify_dataframe(self, df: pd.DataFrame, 
                          text_column: str = 'review_text_clean') -> pd.DataFrame:
        """
        Classify entire dataframe
        
        Args:
            df: Input DataFrame
            text_column: Column containing text to classify
            
        Returns:
            DataFrame with 'claim_type' column added
        """
        print("Classifying claims as AI or Manual...")
        
        if self.use_ml and self.model is not None:
            print("  Using ML model...")
            df['claim_type'] = self.predict(df[text_column].tolist())
        else:
            print("  Using rule-based classification...")
            df['claim_type'] = df[text_column].apply(self.classify_rule_based)
        
        # Print distribution
        print("\nClassification distribution:")
        print(df['claim_type'].value_counts())
        print(f"\nPercentages:")
        print(df['claim_type'].value_counts(normalize=True) * 100)
        
        return df
    
    def train_ml_classifier(self, df: pd.DataFrame, 
                           text_column: str = 'review_text_clean',
                           label_column: str = 'claim_type',
                           test_size: float = 0.2) -> Dict:
        """
        Train ML classifier
        
        Args:
            df: DataFrame with labeled data
            text_column: Column containing text
            label_column: Column containing labels ('ai' or 'manual')
            test_size: Test set size
            
        Returns:
            Dictionary with training results
        """
        print("\nTraining ML classifier...")
        
        # Filter to only ai and manual (exclude unknown)
        df_train = df[df[label_column].isin(['ai', 'manual'])].copy()
        print(f"Training samples: {len(df_train)}")
        print(f"  AI: {(df_train[label_column] == 'ai').sum()}")
        print(f"  Manual: {(df_train[label_column] == 'manual').sum()}")
        
        if len(df_train) < 50:
            print("⚠ Warning: Too few training samples. Need at least 50.")
            return {}
        
        # Prepare data
        X = df_train[text_column]
        y = df_train[label_column]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Create TF-IDF features
        print("Creating TF-IDF features...")
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8
        )
        
        X_train_vec = self.vectorizer.fit_transform(X_train)
        X_test_vec = self.vectorizer.transform(X_test)
        
        # Train model
        print("Training Logistic Regression model...")
        self.model = LogisticRegression(
            class_weight='balanced',
            max_iter=1000,
            random_state=42
        )
        self.model.fit(X_train_vec, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_vec)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n✓ Model trained successfully!")
        print(f"Accuracy: {accuracy:.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        print("\nConfusion Matrix:")
        cm = confusion_matrix(y_test, y_pred, labels=['ai', 'manual'])
        print(f"                Predicted")
        print(f"                AI    Manual")
        print(f"Actual   AI     {cm[0,0]:<5} {cm[0,1]:<5}")
        print(f"         Manual {cm[1,0]:<5} {cm[1,1]:<5}")
        
        # Get top features for each class
        print("\nTop AI indicators:")
        self._print_top_features('ai', n=10)
        
        print("\nTop Manual indicators:")
        self._print_top_features('manual', n=10)
        
        self.use_ml = True
        
        return {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, y_pred, output_dict=True),
            'confusion_matrix': cm
        }
    
    def _print_top_features(self, class_label: str, n: int = 10):
        """Print top features for a class"""
        if self.model is None or self.vectorizer is None:
            return
        
        class_idx = list(self.model.classes_).index(class_label)
        feature_names = np.array(self.vectorizer.get_feature_names_out())
        top_indices = np.argsort(self.model.coef_[class_idx])[-n:][::-1]
        
        for i, idx in enumerate(top_indices, 1):
            print(f"  {i}. {feature_names[idx]} ({self.model.coef_[class_idx][idx]:.3f})")
    
    def predict(self, texts: List[str]) -> List[str]:
        """
        Predict class for new texts
        
        Args:
            texts: List of texts to classify
            
        Returns:
            List of predictions ('ai' or 'manual')
        """
        if self.model is None or self.vectorizer is None:
            raise ValueError("Model not trained. Call train_ml_classifier first.")
        
        X_vec = self.vectorizer.transform(texts)
        return self.model.predict(X_vec).tolist()
    
    def save_model(self, model_path: str, vectorizer_path: str):
        """Save trained model and vectorizer"""
        if self.model is None or self.vectorizer is None:
            print("No model to save")
            return
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.vectorizer, vectorizer_path)
        print(f"✓ Model saved to {model_path}")
        print(f"✓ Vectorizer saved to {vectorizer_path}")
    
    def load_model(self, model_path: str, vectorizer_path: str):
        """Load trained model and vectorizer"""
        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)
        self.use_ml = True
        print("✓ Model loaded successfully")


if __name__ == "__main__":
    # Test classifier
    sample_texts = [
        "The AI claim process was incredibly fast. I just uploaded photos through the app and got approved in 5 minutes!",
        "I had to wait 3 weeks for an adjuster to come inspect my car. Very slow and traditional process.",
        "The automated system denied my claim instantly without human review.",
        "After filing paperwork, I waited months for a human inspector to review my case."
    ]
    
    classifier = ClaimClassifier()
    
    print("Rule-based classification:")
    for text in sample_texts:
        result = classifier.classify_rule_based(text)
        print(f"{result}: {text[:80]}...")

