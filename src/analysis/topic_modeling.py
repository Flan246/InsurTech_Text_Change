"""Topic modeling using LDA"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from gensim import corpora
from gensim.models import LdaModel, CoherenceModel
from gensim.parsing.preprocessing import STOPWORDS
import warnings
warnings.filterwarnings('ignore')


class TopicModeler:
    """Perform topic modeling on insurance reviews"""
    
    def __init__(self, config: dict = None):
        """
        Initialize topic modeler
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.num_topics = self.config.get('analysis', {}).get('topic_modeling', {}).get('num_topics', 8)
        self.passes = self.config.get('analysis', {}).get('topic_modeling', {}).get('passes', 10)
        self.iterations = self.config.get('analysis', {}).get('topic_modeling', {}).get('iterations', 100)
        
        self.dictionary = None
        self.corpus = None
        self.model = None
        self.coherence_score = None
    
    def prepare_data(self, df: pd.DataFrame, 
                    tokens_column: str = 'tokens_clean') -> Tuple:
        """
        Prepare data for topic modeling
        
        Args:
            df: Input DataFrame
            tokens_column: Column containing tokenized text
            
        Returns:
            Tuple of (texts, dictionary, corpus)
        """
        print("Preparing data for topic modeling...")
        
        # Get tokens (assume already preprocessed)
        texts = df[tokens_column].tolist()
        
        # Create dictionary
        self.dictionary = corpora.Dictionary(texts)
        
        # Filter extremes
        self.dictionary.filter_extremes(no_below=5, no_above=0.5, keep_n=500)
        
        # Create corpus
        self.corpus = [self.dictionary.doc2bow(text) for text in texts]
        
        print(f"✓ Dictionary size: {len(self.dictionary)}")
        print(f"✓ Corpus size: {len(self.corpus)} documents")
        
        return texts, self.dictionary, self.corpus
    
    def train_lda(self, df: pd.DataFrame = None, 
                  tokens_column: str = 'tokens_clean',
                  texts: List = None) -> LdaModel:
        """
        Train LDA model
        
        Args:
            df: Input DataFrame (if not already prepared)
            tokens_column: Column with tokens
            texts: Pre-processed texts (optional)
            
        Returns:
            Trained LDA model
        """
        print(f"\nTraining LDA model with {self.num_topics} topics...")
        
        # Prepare data if not done already
        if self.corpus is None:
            if df is not None:
                texts, _, _ = self.prepare_data(df, tokens_column)
            elif texts is not None:
                self.dictionary = corpora.Dictionary(texts)
                self.corpus = [self.dictionary.doc2bow(text) for text in texts]
            else:
                raise ValueError("Must provide either df or texts")
        
        # Train LDA model
        self.model = LdaModel(
            corpus=self.corpus,
            id2word=self.dictionary,
            num_topics=self.num_topics,
            passes=self.passes,
            iterations=self.iterations,
            random_state=42,
            alpha='auto',
            eta='auto'
        )
        
        # Calculate coherence score
        if texts is not None or df is not None:
            if texts is None:
                texts = df[tokens_column].tolist()
            
            coherence_model = CoherenceModel(
                model=self.model,
                texts=texts,
                dictionary=self.dictionary,
                coherence='c_v'
            )
            self.coherence_score = coherence_model.get_coherence()
        
        print(f"✓ Model trained")
        if self.coherence_score:
            print(f"✓ Coherence score: {self.coherence_score:.4f}")
        
        return self.model
    
    def get_topics(self, num_words: int = 10) -> List[Tuple]:
        """
        Get top words for each topic
        
        Args:
            num_words: Number of top words to show
            
        Returns:
            List of topics with top words
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        topics = []
        for idx in range(self.num_topics):
            topic_words = self.model.show_topic(idx, num_words)
            topics.append((idx, topic_words))
        
        return topics
    
    def print_topics(self, num_words: int = 10):
        """Print topics with their top words"""
        topics = self.get_topics(num_words)
        
        print(f"\n{'='*60}")
        print(f"DISCOVERED TOPICS ({self.num_topics} topics)")
        print(f"{'='*60}\n")
        
        for topic_id, words in topics:
            print(f"Topic {topic_id}:")
            word_str = ", ".join([f"{word}({prob:.3f})" for word, prob in words])
            print(f"  {word_str}\n")
    
    def assign_topics_to_documents(self, df: pd.DataFrame,
                                  tokens_column: str = 'tokens_clean') -> pd.DataFrame:
        """
        Assign dominant topic to each document
        
        Args:
            df: Input DataFrame
            tokens_column: Column with tokens
            
        Returns:
            DataFrame with topic assignments
        """
        print("Assigning topics to documents...")
        
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        # Get topic distributions for each document
        topic_assignments = []
        topic_probs = []
        
        for tokens in df[tokens_column]:
            bow = self.dictionary.doc2bow(tokens)
            topic_dist = self.model.get_document_topics(bow)
            
            if topic_dist:
                # Get dominant topic
                dominant_topic = max(topic_dist, key=lambda x: x[1])
                topic_assignments.append(dominant_topic[0])
                topic_probs.append(dominant_topic[1])
            else:
                topic_assignments.append(-1)
                topic_probs.append(0.0)
        
        df['dominant_topic'] = topic_assignments
        df['topic_probability'] = topic_probs
        
        print(f"✓ Topics assigned")
        print("\nTopic distribution:")
        print(df['dominant_topic'].value_counts().sort_index())
        
        return df
    
    def analyze_topics_by_group(self, df: pd.DataFrame,
                               group_column: str = 'claim_type') -> pd.DataFrame:
        """
        Analyze topic distribution by group (e.g., AI vs Manual)
        
        Args:
            df: DataFrame with topics and groups
            group_column: Column defining groups
            
        Returns:
            Cross-tabulation of topics and groups
        """
        if 'dominant_topic' not in df.columns:
            raise ValueError("Topics not assigned. Call assign_topics_to_documents first")
        
        print(f"\nTopic distribution by {group_column}:")
        
        # Create cross-tabulation
        crosstab = pd.crosstab(
            df[group_column],
            df['dominant_topic'],
            normalize='index'
        ) * 100  # Convert to percentages
        
        print(crosstab.round(2))
        
        return crosstab
    
    def label_topics(self, topics: List[Tuple] = None) -> Dict[int, str]:
        """
        Generate human-readable labels for topics
        
        Args:
            topics: List of topics (optional, will use model's topics if None)
            
        Returns:
            Dictionary mapping topic IDs to labels
        """
        if topics is None:
            topics = self.get_topics(num_words=5)
        
        labels = {}
        for topic_id, words in topics:
            # Take top 3 words as label
            top_words = [word for word, _ in words[:3]]
            label = " / ".join(top_words)
            labels[topic_id] = label
        
        return labels
    
    def get_sample_documents(self, df: pd.DataFrame, topic_id: int,
                           text_column: str = 'review_text',
                           n: int = 3) -> List[str]:
        """
        Get sample documents for a specific topic
        
        Args:
            df: DataFrame with documents
            topic_id: Topic ID to sample from
            text_column: Column with original text
            n: Number of samples
            
        Returns:
            List of sample documents
        """
        if 'dominant_topic' not in df.columns:
            raise ValueError("Topics not assigned")
        
        # Filter documents with this dominant topic
        topic_docs = df[df['dominant_topic'] == topic_id]
        
        if len(topic_docs) == 0:
            return []
        
        # Sort by topic probability and get top n
        topic_docs = topic_docs.sort_values('topic_probability', ascending=False)
        samples = topic_docs[text_column].head(n).tolist()
        
        return samples
    
    def optimize_num_topics(self, df: pd.DataFrame,
                          tokens_column: str = 'tokens_clean',
                          topic_range: range = range(2, 15)) -> Dict[int, float]:
        """
        Find optimal number of topics using coherence score
        
        Args:
            df: Input DataFrame
            tokens_column: Column with tokens
            topic_range: Range of topic numbers to try
            
        Returns:
            Dictionary mapping num_topics to coherence scores
        """
        print("Optimizing number of topics...")
        
        texts = df[tokens_column].tolist()
        coherence_scores = {}
        
        for num_topics in topic_range:
            print(f"  Testing {num_topics} topics...")
            
            # Train model
            model = LdaModel(
                corpus=self.corpus,
                id2word=self.dictionary,
                num_topics=num_topics,
                passes=5,
                iterations=50,
                random_state=42
            )
            
            # Calculate coherence
            coherence_model = CoherenceModel(
                model=model,
                texts=texts,
                dictionary=self.dictionary,
                coherence='c_v'
            )
            coherence = coherence_model.get_coherence()
            coherence_scores[num_topics] = coherence
            
            print(f"    Coherence: {coherence:.4f}")
        
        # Find optimal
        optimal = max(coherence_scores, key=coherence_scores.get)
        print(f"\n✓ Optimal number of topics: {optimal} (coherence: {coherence_scores[optimal]:.4f})")
        
        return coherence_scores


if __name__ == "__main__":
    # Test topic modeler
    sample_data = {
        'tokens_clean': [
            ['ai', 'claim', 'fast', 'approved', 'minutes'],
            ['adjuster', 'slow', 'wait', 'weeks', 'inspection'],
            ['app', 'photo', 'instant', 'settlement', 'easy'],
            ['manual', 'process', 'lengthy', 'paperwork', 'confusing'],
            ['automated', 'quick', 'transparent', 'digital'],
            ['traditional', 'delay', 'frustrated', 'communication']
        ] * 3,  # Repeat to have more documents
        'claim_type': ['ai', 'manual', 'ai', 'manual', 'ai', 'manual'] * 3
    }
    
    df = pd.DataFrame(sample_data)
    
    modeler = TopicModeler()
    modeler.prepare_data(df)
    modeler.train_lda(df)
    
    print("\nTopics discovered:")
    modeler.print_topics(num_words=5)
    
    df = modeler.assign_topics_to_documents(df)
    print("\nTopic assignments:")
    print(df[['claim_type', 'dominant_topic', 'topic_probability']].head())
    
    crosstab = modeler.analyze_topics_by_group(df)

