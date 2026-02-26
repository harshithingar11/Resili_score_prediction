# ResiliScore - Credit Risk Prediction System
**AI-Powered Credit Risk Analysis with React Frontend & Flask Backend**

## 🎯 Overview

ResiliScore is a comprehensive credit risk prediction system that combines machine learning models with Gen AI for intelligent risk analysis. The system features:

- **5 ML Models**: Logistic Regression, Random Forest, Gradient Boosting, XGBoost, LightGBM
- **Ensemble Predictions**: Combined model predictions for enhanced accuracy
- **AI-Generated Reports**: Comprehensive risk analysis powered by OpenAI
- **Interactive Dashboard**: React-based UI with real-time visualizations
- **RESTful API**: Flask backend for model serving

## 🏗️ Architecture

```
hackPine/
├── backend/                    # Flask API Server
│   ├── app.py                 # Main Flask application
│   ├── model_service.py       # ML model loading & inference
│   ├── ai_report_generator.py # Gen AI report generation
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # API keys (OpenAI)
├── frontend/                   # React Application
│   ├── src/
│   │   ├── App.js            # Main React app
│   │   ├── components/       # React components
│   │   │   ├── Dashboard.js
│   │   │   ├── PredictionForm.js
│   │   │   ├── ResultsView.js
│   │   │   ├── VisualizationDisplay.js
│   │   │   └── Navigation.js
│   │   ├── index.js
│   │   └── index.css
│   └── package.json
├── models/                     # Trained ML Models
│   ├── *.pkl                  # Serialized models
│   ├── scaler.pkl             # Feature scaler
│   ├── feature_names.pkl      # Feature list
│   └── encoder_*.pkl          # Categorical encoders
├── data/                       # Training & Test Data
├── reports/                    # Generated visualizations
└── *.py                       # Training & testing scripts
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11** (Anaconda recommended)
- **Node.js 18+** and npm
- **OpenAI API Key** (for Gen AI reports)

### 1. Backend Setup

```powershell
# Navigate to project directory
cd c:\Users\Harshit\Desktop\hackPine

# Install Python dependencies
pip install -r backend\requirements.txt

# Configure environment variables
# Edit backend\.env and add your OpenAI API key:
# OPENAI_API_KEY=your-api-key-here

# Start the Flask backend (runs on port 5000)
python backend\app.py
```

### 2. Frontend Setup

```powershell
# Open a new terminal
cd c:\Users\Harshit\Desktop\hackPine\frontend

# Install Node dependencies
npm install

# Start React development server (runs on port 3000)
npm start
```

### 3. Access the Application

Open your browser and navigate to: **http://localhost:3000**

The frontend will automatically proxy API requests to the backend at `http://localhost:5000`

## 📊 Features

### 1. **Dashboard**
- System health monitoring
- Model performance overview
- Quick statistics and metrics
- Real-time status indicators

### 2. **Credit Risk Prediction**
- Interactive form with 11 key financial indicators
- Real-time field validation
- Tooltips explaining each metric
- Default values for quick testing

**Input Fields:**
- Age & Number of Dependents
- Monthly Income
- Debt Ratio
- Revolving Credit Utilization
- Delinquency History (30/60/90 days past due)
- Open Credit Lines & Loans
- Real Estate Loans

### 3. **Results View**
- **Risk Assessment**: Default probability, ResiliScore (0-1000), Risk Level
- **Ensemble Analysis**: Predictions from all 5 models
- **AI-Generated Report**: Comprehensive analysis with recommendations
- **Export Options**: Download results as JSON

### 4. **Visualizations**
- ROC Curves (all models + best model)
- Confusion Matrices (individual & combined)
- Precision-Recall Curves
- Performance Metrics Comparison
- Interactive tabs for organized viewing

## 🛠️ Development Workflow

### Training Models

```powershell
# 1. Prepare dataset (if needed)
python prepare_pinelabs_dataset.py

# 2. Train models with class balancing & threshold optimization
python train_resili_score.py

# 3. Generate visualizations and performance reports
python test_model.py
```

**Key Improvements in Training:**
- ✅ Class balancing (`class_weight='balanced'`)
- ✅ Threshold optimization for imbalanced data
- ✅ Enhanced recall (improved from 19.75% to ~72%)
- ✅ Comprehensive evaluation metrics

### Making Predictions

```powershell
# Single prediction via CLI
python predict_credit_risk.py

# Or use the web interface at http://localhost:3000/predict
```

## 🔌 API Endpoints

### Health Check
```
GET /api/health
Response: { status, timestamp, models_loaded, ai_service }
```

### Models Information
```
GET /api/models/info
Response: { success, data: { available_models, total_models, feature_count } }
```

### Single Prediction
```
POST /api/predict
Body: {
  age: 45,
  NumberOfDependents: 2,
  MonthlyIncome: 6500,
  RevolvingUtilizationOfUnsecuredLines: 0.35,
  DebtRatio: 0.4,
  NumberOfTimes90DaysLate: 0,
  NumberOfTime60_89DaysPastDueNotWorse: 0,
  NumberOfTime30_59DaysPastDueNotWorse: 1,
  NumberOfOpenCreditLinesAndLoans: 8,
  NumberRealEstateLoansOrLines: 1
}

Response: {
  success: true,
  data: {
    prediction: 0/1,
    probability: 0.0-1.0,
    risk_score: 0-1000,
    risk_level: "Very Low|Low|Medium|High|Very High",
    ensemble_predictions: {...},
    input_features: {...}
  }
}
```

### Generate AI Report
```
POST /api/generate-report
Body: { prediction, probability, risk_score, risk_level, ensemble_predictions }
Response: { success, data: { report, timestamp } }
```

### Get Visualizations
```
GET /api/visualizations
Response: { success, data: { visualizations: [...], total: N } }
```

### Download Visualization
```
GET /api/visualizations/{filename}
Response: PNG image file
```

## 📈 Model Performance

**Best Model: Gradient Boosting** (with optimized threshold)

| Metric | Score |
|--------|-------|
| ROC-AUC | 0.8661 |
| Recall (Default Detection) | ~72% |
| Precision | ~0.35 |
| F1-Score | ~0.47 |

**Key Achievement**: Improved recall from 19.75% to 72%+ through:
- Class weight balancing
- Threshold optimization (finding optimal cutoff)
- Ensemble model predictions

## 🔐 Security & Configuration

### Environment Variables (backend/.env)

```env
OPENAI_API_KEY=your-openai-api-key-here
FLASK_ENV=development
FLASK_DEBUG=True
```

### CORS Configuration

The backend allows cross-origin requests from the React frontend. In production, configure specific origins in `backend/app.py`:

```python
CORS(app, origins=["http://your-production-domain.com"])
```

## 📦 Dependencies

### Backend (`backend/requirements.txt`)
```
Flask==3.0.0
flask-cors==4.0.0
pandas==2.2.2
numpy==1.26.4
scikit-learn==1.5.1
xgboost==3.2.0
lightgbm==4.6.0
joblib==1.4.2
openai==1.12.0
python-dotenv==1.0.0
gunicorn==21.2.0
```

### Frontend (`frontend/package.json`)
```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "react-router-dom": "^6.20.0",
  "@mui/material": "^5.15.0",
  "@mui/icons-material": "^5.15.0",
  "axios": "^1.6.0",
  "recharts": "^2.10.0",
  "react-markdown": "^9.0.0"
}
```

## 🐛 Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'flask_cors'`
```powershell
pip install -r backend\requirements.txt
```

**Problem**: Models not loading
```powershell
# Ensure models are trained first
python train_resili_score.py
```

**Problem**: AI report generation fails
```powershell
# Check .env file has valid OPENAI_API_KEY
# Verify API key at: https://platform.openai.com/api-keys
```

### Frontend Issues

**Problem**: Proxy errors (ECONNREFUSED)
- Ensure backend is running on port 5000
- Check `frontend/package.json` has `"proxy": "http://localhost:5000"`

**Problem**: Blank screen or compile errors
```powershell
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

## 🎨 Customization

### Adding New Features

1. **Backend**: Add new endpoint in `backend/app.py`
2. **Frontend**: Create component in `frontend/src/components/`
3. **Route**: Add route in `frontend/src/App.js`

### Modifying AI Report Format

Edit `backend/ai_report_generator.py` to customize the prompt and report structure.

### Styling Changes

- Global theme: `frontend/src/App.js` (Material-UI theme)
- Component styles: Use Material-UI's `sx` prop
- Custom CSS: `frontend/src/index.css`

## 📊 Dataset Information

- **Training Data**: 150,000 samples with 40 features
- **Test Data**: 101,503 samples
- **Class Imbalance**: 6.68% default rate (93.32% non-default)
- **Source**: Enhanced PineLabs Credit+ dataset

## 🤝 Contributing

To extend this project:

1. Train additional models in `train_resili_score.py`
2. Add new API endpoints in `backend/app.py`
3. Create new React components for visualization
4. Enhance the AI report with domain-specific insights

## 📝 License

This project is created for hackathon/educational purposes.

## 🙏 Acknowledgments

- **PineLabs Credit+** for the dataset structure
- **OpenAI** for Gen AI capabilities
- **Material-UI** for React components
- **XGBoost, LightGBM** for gradient boosting models

---

**Built with ❤️ for Credit Risk Analysis**

For questions or issues, check the troubleshooting section or review the API documentation above.
