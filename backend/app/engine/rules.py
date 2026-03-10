from app.schemas.application import ApplicationInput, Metrics

def calculate_metrics(data: ApplicationInput) -> Metrics:
    fin = data.financials
    req = data.loan_request

    # DSCR = EBITDA / (Existing Debt Service + Estimated New Debt Service)
    new_debt_service = (req.amount / req.tenor_months) * 12 if req.tenor_months > 0 else 0
    total_debt_service = fin.existing_debt_service + new_debt_service

    dscr = fin.ebitda / total_debt_service if total_debt_service > 0 else 999.0
    
    # LTV = Loan Amount / Collateral Value
    ltv = req.amount / req.collateral_value if req.collateral_value > 0 else 999.0

    # D/E = Total Debt / Total Equity
    debt_to_equity = fin.total_debt / fin.total_equity if fin.total_equity > 0 else 999.0
    
    # Current Ratio = Current Assets / Current Liabilities
    current_ratio = fin.current_assets / fin.current_liabilities if fin.current_liabilities > 0 else 2.0 # Default to healthy if not provided

    return Metrics(
        dscr=round(float(dscr), 2),
        ltv=round(float(ltv), 2),
        debt_to_equity=round(float(debt_to_equity), 2),
        current_ratio=round(float(current_ratio), 2)
    )

def evaluate_five_cs(data: ApplicationInput, metrics: Metrics) -> dict:
    return {
        "character": "Strong" if data.client.years_active > 5 else "Moderate",
        "capacity": "Adequate" if metrics.dscr > 1.25 else "Weak",
        "capital": "Sufficient" if metrics.debt_to_equity < 2.0 else "Highly Leveraged",
        "collateral": "Acceptable" if metrics.ltv < 0.8 else "Deficient",
        "conditions": "Stable" if data.client.industry != "High Risk" else "Volatile"
    }
