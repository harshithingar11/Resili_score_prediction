# ResiliScore - Bug Fixes Applied

## Issue
The "Get Prediction" button was not working due to field name mismatches and backend processing errors.

## Root Causes Identified

### 1. Field Name Mismatch (Hyphens vs Underscores)
- **Problem**: The model expected field names with hyphens (`NumberOfTime30-59DaysPastDueNotWorse`) but the frontend was sending underscores (`NumberOfTime30_59DaysPastDueNotWorse`)
- **Impact**: Backend couldn't match features, causing 500 errors
- **Fixed in**: 
  - `frontend/src/components/PredictionForm.js` - Changed field names to use hyphens
  - `backend/model_service.py` - Updated feature engineering to use hyphens

### 2. Optimal Threshold Structure Error  
- **Problem**: `optimal_thresholds.pkl` contains nested dicts like `{'Gradient Boosting': {'threshold_f1': 0.2, 'threshold_recall': 0.1, ...}}` but code expected float values
- **Impact**: TypeError when comparing probabilities to threshold
- **Fixed in**: `backend/model_service.py` line 2 95 - Extract threshold_recall from nested dict

### 3. Categorical Feature Encoding
- **Problem**: Categorical features (`seasonal_spending_pattern`, `stress_indicator_level`, `risk_trajectory`) were created but not encoded to `_encoded` versions
- **Impact**: Missing 3 required features for model input
- **Fixed in**: `backend/model_service.py` - Encoding logic was already present, just needed proper execution order

## Files Modified

### frontend/src/components/PredictionForm.js
- Line 47-49: Changed field names in initial state from underscores to hyphens
- Line 61-63: Updated field name checks in handleChange
- Line 110-112: Updated reset handler field names  
- Line 276-277, 291-292: Changed TextField `name` and `value` attributes to use bracket notation for hyphenated names

### backend/model_service.py
- Line 158-162: Fixed feature calculation to use hyphenated field names
- Line 295-297: Fixed threshold extraction from nested dict structure
- Line 220-241: Added debug prints for encoding categorical features

##Test Results
✅ API Test: 200 OK
✅ Prediction: {"prediction": 0, "risk_level": "Low", "probability": 0.0445}
✅ Model: Gradient Boosting with threshold 0.1 (recall-optimized)

## How to Test
```bash
# Test backend API directly
python test_api_fixed.py

# Test via web UI
# 1. Open http://localhost:3000
# 2. Navigate to "New Prediction"
# 3. Fill form and click "Get Prediction"
# 4. Should navigate to results page with risk assessment
```

## Current Server Status
- Backend: Running on http://127.0.0.1:5000 (Flask)
- Frontend: Running on http://localhost:3000 (React)  
- Both services confirmed working as of 2026-02-26 19:31

## Notes
- Frontend uses proxy configuration in `package.json` to forward API calls to port 5000
- All 5 models loaded successfully (Logistic Regression, Random Forest, Gradient Boosting, XGBoost, LightGBM)
- OpenAI API key not configured - AI report generation will not work (non-blocking)
