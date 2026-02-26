import pandas as pd
import sys
sys.path.append('backend')
from model_service import ModelService

# Initialize service
service = ModelService()

# Test data (same as API test)
test_data = {
    "age": 45,
    "NumberOfDependents": 2,
    "MonthlyIncome": 6500,
    "RevolvingUtilizationOfUnsecuredLines": 0.35,
    "DebtRatio": 0.4,
    "NumberOfTimes90DaysLate": 0,
    "NumberOfTime60-89DaysPastDueNotWorse": 0,
    "NumberOfTime30-59DaysPastDueNotWorse": 1,
    "NumberOfOpenCreditLinesAndLoans": 8,
    "NumberRealEstateLoansOrLines": 1
}

print("Test Data:", test_data)
print(f"\nExpected features ({len(service.feature_names)}): {service.feature_names[:10]}...")

# Convert to DataFrame
df = pd.DataFrame([test_data])
print(f"\nInput DataFrame columns ({len(df.columns)}): {list(df.columns)}")

# Engineer features
df_engineered = service._engineer_features(df)
print(f"\nAfter _engineer_features ({len(df_engineered.columns)}): {list(df_engineered.columns)}")

# Check for missing features
missing = set(service.feature_names) - set(df_engineered.columns)
print(f"\nMissing features ({len(missing)}): {missing}")

#Try full preprocessing
try:
    result = service.predict(test_data)
    print(f"\n✅ SUCCESS! Prediction: {result}")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
