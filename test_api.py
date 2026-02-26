import requests
import json

# Test the predict endpoint
url = "http://localhost:5000/api/predict"

# Test payload matching frontend format
payload = {
    "data": {
        "age": 45,
        "NumberOfDependents": 2,
        "MonthlyIncome": 6500,
        "RevolvingUtilizationOfUnsecuredLines": 0.35,
        "DebtRatio": 0.4,
        "NumberOfTimes90DaysLate": 0,
        "NumberOfTime60_89DaysPastDueNotWorse": 0,
        "NumberOfTime30_59DaysPastDueNotWorse": 1,
        "NumberOfOpenCreditLinesAndLoans": 8,
        "NumberRealEstateLoansOrLines": 1
    },
    "model": "best",
    "include_probability": True,
    "include_explanation": False
}

print("Testing API endpoint...")
print(f"Payload: {json.dumps(payload, indent=2)}")

try:
    response = requests.post(url, json=payload)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")
