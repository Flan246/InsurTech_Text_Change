# InsurTech Text Mining - Usage Guide

## Quick Start

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python setup_nltk.py
```

### 2. Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 3. Data Collection

```bash
# Run scrapers to collect data
python -m src.scraper.run_scrapers --max-per-company 200 --output data/raw
```

**Expected output:**
- Raw data saved to `data/raw/insurance_reviews_YYYYMMDD_HHMMSS.csv`
- Summary saved to `data/raw/summary_YYYYMMDD_HHMMSS.txt`

### 4. Run Complete Analysis

```bash
# Run full analysis pipeline (supports wildcard patterns)
# On Windows, Linux, and macOS - the script handles wildcards automatically
python run_analysis.py --data data/raw/insurance_reviews_*.csv

# Or specify exact file path
python run_analysis.py --data data/raw/insurance_reviews_20260107_220203.csv

# The script will automatically combine multiple CSV files if pattern matches multiple files
```

**This will:**
1. Clean and preprocess text
2. Classify claims as AI or Manual
3. Extract features (speed, transparency, satisfaction, trust)
4. Perform sentiment analysis
5. Run topic modeling
6. Conduct comparative statistical analysis
7. Generate visualizations

**Output:**
- Processed data: `data/processed/full_analysis_results.csv`
- Visualizations: `output/figures/*.png`
- Statistical results: `output/tables/*.csv`

## Alternative: Step-by-Step Analysis

### Step 1: Data Collection

```python
from src.scraper.trustpilot_scraper import TrustpilotScraper
import yaml

with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

scraper = TrustpilotScraper(config)
reviews = scraper.scrape('lemonade', max_reviews=100)
scraper.save_reviews('data/raw/lemonade_reviews.csv')
```

### Step 2: Text Preprocessing

```python
from src.preprocessing.cleaner import TextCleaner
import pandas as pd

df = pd.read_csv('data/raw/insurance_reviews.csv')
cleaner = TextCleaner(config)
df_clean = cleaner.clean_dataframe(df)
df_clean.to_csv('data/processed/cleaned_reviews.csv', index=False)
```

### Step 3: Classification

```python
from src.preprocessing.classifier import ClaimClassifier

classifier = ClaimClassifier(config)
df_clean = classifier.classify_dataframe(df_clean)
```

### Step 4: Feature Extraction

```python
from src.preprocessing.feature_extractor import FeatureExtractor

extractor = FeatureExtractor(config)
df_clean = extractor.extract_features(df_clean)
```

### Step 5: Sentiment Analysis

```python
from src.analysis.sentiment_analyzer import SentimentAnalyzer

analyzer = SentimentAnalyzer(config)
df_clean = analyzer.analyze_dataframe(df_clean)
df_clean = analyzer.aspect_based_sentiment(df_clean)
```

### Step 6: Topic Modeling

```python
from src.analysis.topic_modeling import TopicModeler

modeler = TopicModeler(config)
modeler.train_lda(df_clean, tokens_column='tokens_clean')
modeler.print_topics(num_words=10)
df_clean = modeler.assign_topics_to_documents(df_clean)
```

### Step 7: Comparative Analysis

```python
from src.analysis.comparative_analysis import ComparativeAnalyzer

analyzer = ComparativeAnalyzer(config)
results = analyzer.comprehensive_comparison(df_clean)
corr_matrix = analyzer.correlation_analysis(df_clean)
```

### Step 8: Visualization

```python
from src.visualization.plots import Visualizer

viz = Visualizer(config)
viz.generate_all_plots(df_clean, corr_matrix, topic_crosstab, topic_labels)
```

## Using Jupyter Notebooks

```bash
# Start Jupyter
jupyter notebook

# Open notebooks/00_full_analysis_pipeline.ipynb
```

The notebook provides an interactive, step-by-step walkthrough of the entire analysis.

## Configuration

Edit `config.yaml` to customize:

- **Target companies**: Add/remove insurance companies to scrape
- **Keywords**: Modify claim-related and tech-related keywords
- **Analysis parameters**: Adjust topic model settings, sentiment thresholds, etc.
- **Visualization settings**: Change colors, DPI, formats

## Data Schema

### Input CSV Format

```csv
review_id,company,user_id_hash,rating,date,review_text,tech_mentioned,claim_related,source
```

### Output CSV Format

Includes all input fields plus:
- `review_text_clean`: Cleaned text
- `tokens`, `tokens_clean`, `lemmatized`: Tokenized versions
- `claim_type`: AI, manual, or unknown
- `sentiment_compound`, `sentiment_label`: Sentiment scores
- `risk_perception_index`: Custom metric
- Feature scores: `speed_net_score`, `transparency_score`, etc.
- `dominant_topic`: Assigned topic ID

## Common Issues

### Issue 1: ModuleNotFoundError

**Solution:** Make sure you're in the project root and have activated the virtual environment.

```bash
cd InsurTech_Text_Change
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### Issue 2: NLTK Data Not Found

**Solution:** Run the NLTK setup script:

```bash
python setup_nltk.py
```

### Issue 3: Scraper Blocked/Rate Limited

**Solution:** 
- Increase delay in `config.yaml`: `delay_between_requests: 5`
- Use smaller batches: `--max-per-company 50`
- Consider using VPN or rotating proxies

### Issue 4: Memory Error with Large Datasets

**Solution:**
- Process data in chunks
- Reduce `max_features` in TF-IDF vectorizer
- Use sampling for topic modeling

## Tips for Best Results

1. **Data Collection:**
   - Aim for at least 1000 reviews per claim type (AI/Manual)
   - Include diverse insurance companies
   - Filter for recent reviews (last 3 years)

2. **Classification:**
   - Manually label 300-500 samples for supervised learning
   - Review edge cases and adjust keywords
   - Aim for >85% classification accuracy

3. **Topic Modeling:**
   - Experiment with 5-12 topics
   - Use coherence score to optimize
   - Manually inspect and label topics

4. **Statistical Analysis:**
   - Check assumptions (normality, equal variance)
   - Report effect sizes, not just p-values
   - Use multiple testing correction if needed

## Next Steps

After completing the analysis:

1. Review visualizations in `output/figures/`
2. Examine statistical results in `output/tables/`
3. Write up findings using the results
4. Consider extending to research directions B or C

## Support

For issues or questions:
1. Check this guide
2. Review code documentation
3. Open an issue in the repository

