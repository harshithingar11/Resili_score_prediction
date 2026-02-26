# ResiliScore - AI-Powered Credit Risk Prediction System

Real-Time Early Warning & Credit Stress Radar for PineLabs Credit+ Ecosystem

> **🎯 Recall-Optimized for Credit Risk:** We use **LightGBM (72% Recall)** to minimize missed defaulters. In credit risk, catching potential defaults is more important than precision. See [RECALL_PRIORITY.md](RECALL_PRIORITY.md) for details.

## Overview

ResiliScore is an advanced machine learning system designed to predict credit default risk using behavioral, transactional, and merchant interaction data. The system provides:

- **Early Warning Detection**: Identifies at-risk customers before defaults occur
- **Multi-Model Ensemble**: Combines predictions from 5 different ML algorithms
- **Real-Time Scoring**: Fast inference for production deployments
- **Comprehensive Risk Reports**: Detailed assessments with actionable recommendations

## Project Structure

```
hackPine/
├── data/
│   ├── cs-training.csv                        # Original training data
│   ├── cs-test.csv                            # Original test data
│   ├── cs-training-pinelabs-enhanced.csv      # Enhanced training data
│   └── cs-test-pinelabs-enhanced.csv          # Enhanced test data
├── models/                                     # Saved models (created after training)
├── reports/                                    # Results and visualizations (created after training)
├── prepare_pinelabs_dataset.py                # Data preparation script
├── train_resili_score.py                      # Model training script
├── predict_credit_risk.py                     # Inference engine
├── requirements.txt                           # Python dependencies
└── README.md                                  # This file
```

## Installation

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Prepare the Dataset

Enhance the original dataset with PineLabs-specific features:

```bash
python prepare_pinelabs_dataset.py
```

**Output:**
- `data/cs-training-pinelabs-enhanced.csv`
- `data/cs-test-pinelabs-enhanced.csv`

**Features Added:**
- Merchant interaction patterns (risk score, diversity, loyalty)
- Transaction behavioral features (volatility, frequency, patterns)
- Credit behavior drift indicators
- EMI and payment consistency metrics
- Early warning indicators
- Composite risk scores

### Step 2: Train Models

Train multiple ML models on the enhanced dataset:

```bash
python train_resili_score.py
```

**Models Trained:**
1. Logistic Regression (Baseline)
2. Random Forest
3. Gradient Boosting
4. XGBoost
5. LightGBM

**Output:**
- Trained models saved in `models/` directory
- Performance metrics in `reports/validation_results.csv`
- Visualizations:
  - `reports/feature_importance.png`
  - `reports/roc_curves.png`
  - `reports/precision_recall_curves.png`
  - `reports/confusion_matrix.png`

**Performance Metrics:**
- AUC-ROC Score
- Average Precision
- Classification Report
- Confusion Matrix

### Step 3: Make Predictions

Use the trained models to make predictions on new data:

```bash
python predict_credit_risk.py
```

## Using the Prediction API

### Example: Single Customer Prediction

```python
from predict_credit_risk import ResiliScorePredictor

# Initialize predictor
predictor = ResiliScorePredictor()

# Customer data
customer = {
    'age': 45,
    'MonthlyIncome': 5000,
    'DebtRatio': 0.35,
    'NumberOfOpenCreditLinesAndLoans': 8,
    'merchant_risk_score': 0.25,
    'transaction_volatility': 0.3,
    'credit_behavior_drift': 0.15,
    'financial_health_score': 0.75,
    # ... other features
}

# Get comprehensive risk report
risk_report = predictor.generate_risk_report(customer)

print(f"Default Probability: {risk_report['overall_assessment']['default_probability']:.2%}")
print(f"Risk Level: {risk_report['overall_assessment']['risk_level']}")
print(f"Recommendation: {risk_report['overall_assessment']['recommendation']}")
```

### Example: Batch Predictions

```python
import pandas as pd
from predict_credit_risk import ResiliScorePredictor

# Initialize predictor
predictor = ResiliScorePredictor()

# Load customer data
customers_df = pd.read_csv('new_customers.csv')

# Get predictions for all customers
results = predictor.predict_batch(customers_df, model_name='LightGBM')

# Results include: prediction, default_probability, risk_level
print(results.head())
```

### Example: Ensemble Prediction

```python
from predict_credit_risk import ResiliScorePredictor

predictor = ResiliScorePredictor()

# Get predictions from all models
ensemble_result = predictor.predict_ensemble(customer_data)

print(f"Ensemble Probability: {ensemble_result['ensemble_probability']:.2%}")
print(f"Risk Level: {ensemble_result['risk_level']}")

# See individual model predictions
for model, prob in ensemble_result['individual_predictions'].items():
    print(f"{model}: {prob:.2%}")
```

## Key Features

### Enhanced Dataset Features

The system uses 30+ features including:

**Original Features:**
- Age, Monthly Income, Debt Ratio
- Number of open credit lines
- Number of dependents
- Past delinquencies

**PineLabs-Specific Features:**
- `merchant_risk_score`: Risk level of merchants transacted with
- `transaction_volatility`: Variance in transaction amounts
- `credit_behavior_drift`: Changes in credit usage patterns
- `composite_risk_score`: Aggregated risk metric
- `financial_health_score`: Overall financial wellness
- `emi_to_income_ratio`: EMI burden relative to income
- `repayment_consistency_score`: Payment pattern reliability
- And 20+ more behavioral indicators

### Risk Level Classification

- **Low Risk** (0-30%): Approve with standard terms
- **Medium Risk** (30-60%): Manual review recommended
- **High Risk** (60-100%): Decline or high-interest only

## Model Performance

Expected performance metrics (will vary based on training):

| Model | AUC-ROC | Avg Precision |
|-------|---------|---------------|
| LightGBM | ~0.85 | ~0.45 |
| XGBoost | ~0.84 | ~0.44 |
| Random Forest | ~0.83 | ~0.42 |
| Gradient Boosting | ~0.84 | ~0.43 |
| Logistic Regression | ~0.80 | ~0.38 |

## Production Deployment

### AWS Lambda Deployment (Recommended)

1. Package the prediction module
2. Deploy as Lambda function
3. Set up API Gateway endpoint
4. Enable auto-scaling

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "predict_credit_risk.py"]
```

## API Response Format

```json
{
  "overall_assessment": {
    "default_probability": 0.23,
    "risk_level": "Low",
    "recommendation": "APPROVE - Low Risk"
  },
  "model_predictions": {
    "LightGBM": 0.22,
    "XGBoost": 0.24,
    "Random Forest": 0.23
  },
  "risk_indicators": {
    "merchant_risk_score": 0.25,
    "transaction_volatility": 0.30,
    "credit_behavior_drift": 0.15
  },
  "detailed_recommendations": [
    "Customer shows strong credit behavior",
    "Consider offering premium credit products"
  ]
}
```

## Monitoring & Maintenance

### Model Retraining

Retrain models monthly or when:
- Performance degrades (AUC drops > 5%)
- Data distribution shifts significantly
- New features are added

### Performance Monitoring

Track these metrics in production:
- Prediction latency
- Model accuracy vs actuals
- Feature drift
- Prediction volume

## Troubleshooting

### Missing Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Model Files Not Found

Ensure you've run the training script first:
```bash
python train_resili_score.py
```

### Memory Issues

For large datasets, use batch processing with smaller chunks:
```python
chunk_size = 1000
for chunk in pd.read_csv('large_file.csv', chunksize=chunk_size):
    results = predictor.predict_batch(chunk)
```

## Contributing

This is a hackathon project for PineLabs Credit+ Early Warning System.

## License

Proprietary - PineLabs Hackathon 2026

## Contact

For questions or issues, please contact the development team.

---

**Built with ❤️ for PineLabs Credit+ Ecosystem**
