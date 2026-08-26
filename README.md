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
# Run all scrapers
python -m src.scraper.run_scrapers --max-per-company 200

# Or use targeted collection for tech companies
python -m src.scraper.targeted_collection

# Or supplement specific companies
python -m src.scraper.supplement_tech_companies
```

**Data will be saved to**: `data/raw/insurance_reviews_*.csv`

### 2. Complete Analysis (Recommended - All-in-one pipeline)

**Use the integrated analysis script** which runs all steps automatically:

```bash
# Run complete analysis pipeline (recommended)
python run_analysis.py --data "data/raw/*.csv"
```

This single command will execute:
1. ✅ Load and combine all raw data files
2. ✅ Text preprocessing and cleaning
3. ✅ AI/Manual classification
4. ✅ Feature extraction (speed, transparency, satisfaction, trust)
5. ✅ Sentiment analysis (VADER + aspect-based)
6. ✅ Topic modeling (LDA)
7. ✅ Comparative analysis (statistical tests, effect sizes)
8. ✅ Generate all visualizations

**Outputs**:
- `data/processed/full_analysis_results.csv` - Complete processed data
- `output/tables/comparison_results.csv` - Statistical comparison results
- `output/tables/correlation_matrix.csv` - Correlation analysis
- `output/figures/` - All visualization charts (8-10 figures)

### 3. Alternative: Step-by-step with Jupyter Notebooks

If you prefer interactive analysis, use the notebooks in order:
- `notebooks/01_data_exploration.ipynb` - Explore raw data
- `notebooks/02_preprocessing.ipynb` - Text cleaning and classification
- `notebooks/03_sentiment_analysis.ipynb` - Sentiment analysis
- `notebooks/04_topic_modeling.ipynb` - Topic modeling
- `notebooks/05_comparative_analysis.ipynb` - Statistical comparison

### 4. Generate Report

After running analysis, fill in the report template:
- `output/report/REPORT_TEMPLATE.md` - Academic report template

**Note**: The template includes sections for methodology, results, and discussion. Copy relevant findings from the analysis output.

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


## Ethical Considerations

- Only collect publicly available reviews
- Respect robots.txt and website ToS
- Anonymize user identifiers
- Use data solely for research purposes

## License

This project is for academic research purposes only.

## Contact

For questions or collaboration, please open an issue in the repository.

