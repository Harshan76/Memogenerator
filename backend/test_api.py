import requests
import json

url = "http://localhost:8000/api/v1/applications/analyze"
payload = {
  "client": {
    "company_name": "Stark Industries LLC",
    "industry": "Defense & Technology",
    "years_active": 12,
    "kyc_cleared": True
  },
  "loan_request": {
    "amount": 2500000,
    "tenor_months": 60,
    "collateral_value": 3000000
  },
  "financials": {
    "revenue": 15000000,
    "ebitda": 3000000,
    "existing_debt_service": 500000,
    "total_debt": 4000000,
    "total_equity": 8000000
  }
}

response = requests.post(url, json=payload)
print(f"Status Code: {response.status_code}")
print(json.dumps(response.json(), indent=2))
