from pydantic import BaseModel, Field
from typing import Optional, List

class Client(BaseModel):
    company_name: str
    industry: str
    years_active: int
    kyc_cleared: bool = True

class LoanRequest(BaseModel):
    amount: float
    tenor_months: int
    collateral_value: float

class Financials(BaseModel):
    revenue: float
    ebitda: float
    existing_debt_service: float
    total_debt: float
    total_equity: float
    current_assets: float = 0.0
    current_liabilities: float = 0.0

class ApplicationInput(BaseModel):
    client: Client
    loan_request: LoanRequest
    financials: Financials

class Metrics(BaseModel):
    dscr: float
    ltv: float
    debt_to_equity: float
    current_ratio: float = 0.0

class Explainability(BaseModel):
    positives: List[str]
    negatives: List[str]

class Scoring(BaseModel):
    final_score: int
    tier: str
    recommendation: str
    fraud_anomaly_detected: bool
    explainability: Explainability

class CAMResponse(BaseModel):
    application_id: str
    status: str
    metrics: Metrics
    scoring: Scoring
    cam_markdown: str
