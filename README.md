# InsurTech Text Mining: AI Claims vs Manual Claims Analysis

## Project Overview

This project analyzes user reviews of insurance companies to understand how technology (specifically AI-powered claims processing) affects claim transparency and user-perceived risk compared to traditional manual claims processing.

### Research Question
**Does technology reduce perceived "claim risk" by improving claim transparency?**

Specifically: Mining user evaluation differences between "AI rapid assessment" and "manual slow claims processing".

## Project Structure

```
InsurTech_Text_Change/
├── data/
│   ├── raw/                    # Raw scraped data
│   ├── processed/              # Cleaned data
│   └── labeled/                # Labeled data
├── src/
│   ├── scraper/                # Data collection modules
│   ├── preprocessing/          # Data preprocessing
│   ├── analysis/               # Analysis modules
│   └── visualization/          # Visualization modules
├── notebooks/                  # Jupyter analysis notebooks
├── output/                     # Results and reports
├── tests/                      # Unit tests
├── config.yaml                 # Configuration file
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

## Data Schema

### Storage Fields

| Field | Type | Description |
|-------|------|-------------|
| review_id | string | Unique identifier |
| company | string | Insurance company name |
| user_id_hash | string | Anonymized user ID (optional) |
| rating | float | User rating (1-5 scale) |
| date | date | Review date |
| review_text | text | Review content |
| tech_mentioned | boolean | Whether technology is mentioned |
| claim_related | boolean | Whether claim-related |
| source | string | Data source |

## Installation

### 1. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download NLP Models

```bash
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt stopwords wordnet averaged_perceptron_tagger
```

## Usage

### 1. Data Collection

```bash
python src/scraper/run_scrapers.py --config config.yaml
```

### 2. Data Preprocessing

```bash
python src/preprocessing/preprocess.py --input data/raw --output data/processed
```

### 3. Analysis

Run Jupyter notebooks in order:
- `notebooks/01_data_exploration.ipynb`
- `notebooks/02_preprocessing.ipynb`
- `notebooks/03_sentiment_analysis.ipynb`
- `notebooks/04_topic_modeling.ipynb`
- `notebooks/05_comparative_analysis.ipynb`

### 4. Generate Report

```bash
python src/visualization/report_generator.py --output output/report
```

## Methodology

### Data Collection
- **Sources**: Trustpilot, Policygenius, ConsumerAffairs, Reddit
- **Target**: 8,000-15,000 claim-related reviews
- **Companies**: Tech-driven (Lemonade, Root) vs Traditional (Progressive, Geico)

### Text Analysis
1. **Sentiment Analysis**: VADER + aspect-level sentiment
2. **Topic Modeling**: LDA (8 topics)
3. **Risk Perception Index**: Custom metric combining uncertainty, negative intensity, time cost, and transparency
4. **Comparative Statistics**: t-tests, effect size, regression analysis

### Key Metrics
- Sentiment scores (AI vs Manual claims)
- Topic distribution and evolution
- Risk perception scores
- Statistical significance (p < 0.05)

## Expected Outcomes

1. 8,000+ high-quality claim-related reviews
2. AI/Manual classification accuracy > 85%
3. Statistical evidence for research questions
4. 8-10 publication-quality visualizations
5. 15+ page academic report

## Timeline

- **Week 1**: Environment setup, scraper development, data collection
- **Week 2**: Data preprocessing, exploratory analysis
- **Week 3**: Sentiment analysis, topic modeling, comparative analysis
- **Week 4**: Visualization, report writing

## Ethical Considerations

- Only collect publicly available reviews
- Respect robots.txt and website ToS
- Anonymize user identifiers
- Use data solely for research purposes

## License

This project is for academic research purposes only.

## Contact

For questions or collaboration, please open an issue in the repository.

