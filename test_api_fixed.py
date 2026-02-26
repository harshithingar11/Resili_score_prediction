import requests
import json

# Test the predict endpoint with corrected field names
url = "http://localhost:5000/api/predict"

# Test payload with hyphens (matching model expectations)
payload = {
    "data": {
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
    },
    "model": "best",
    "include_probability": True,
    "include_explanation": False
}

print("Testing API endpoint with corrected field names...")
print(f"Payload: {json.dumps(payload, indent=2)}")

try:
    response = requests.post(url, json=payload)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code == 200:
        print("\n✅ SUCCESS! API is working correctly")
    else:
        print(f"\n❌ ERROR: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")
