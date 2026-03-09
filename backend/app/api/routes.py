import uuid
from fastapi import APIRouter, HTTPException
from typing import Dict
from app.schemas.application import ApplicationInput, CAMResponse
from app.engine.rules import calculate_metrics
from app.engine.aggregator import calculate_score
from app.engine.llm_gen import generate_cam

router = APIRouter()

# In-memory storage for the prototype (avoids needing a real DB to just test)
db_mock: Dict[str, dict] = {}

@router.post("/applications/analyze", response_model=CAMResponse)
async def analyze_application(app_input: ApplicationInput):
    # 1. Rules Engine Math
    metrics = calculate_metrics(app_input)
    
    # 2. Score Aggregation + ML Fraud Check
    scoring = calculate_score(app_input, metrics)
    
    # Context payload for the LLM
    context = {
        "client": app_input.client.model_dump(),
        "loan": app_input.loan_request.model_dump(),
        "metrics": metrics.model_dump(),
        "scoring": scoring.model_dump()
    }
    
    # 3. LLM Generation
    cam_markdown = generate_cam(context)
    
    app_id = str(uuid.uuid4())
    
    response = CAMResponse(
        application_id=app_id,
        status="COMPLETED",
        metrics=metrics,
        scoring=scoring,
        cam_markdown=cam_markdown
    )
    
    # Save to mock db
    db_mock[app_id] = {
        "input": app_input.model_dump(),
        "response": response.model_dump()
    }
    
    return response

@router.get("/applications/{app_id}/cam", response_model=CAMResponse)
async def get_cam(app_id: str):
    if app_id not in db_mock:
        raise HTTPException(status_code=404, detail="Application not found")
    return CAMResponse(**db_mock[app_id]["response"])

@router.post("/applications/{app_id}/simulate", response_model=CAMResponse)
async def simulate_scenario(app_id: str, shock_revenue_percent: float = 0.0, shock_rate_percent: float = 0.0):
    if app_id not in db_mock:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Reconstruct input
    app_input = ApplicationInput(**db_mock[app_id]["input"])
    
    # Apply Shocks
    if shock_revenue_percent != 0.0:
        # e.g., if shock is -20%, multiplier is 0.8
        multiplier = 1 + (shock_revenue_percent / 100.0)
        app_input.financials.revenue *= multiplier
        app_input.financials.ebitda *= multiplier # Assume margins stay same for rough shock
        
    if shock_rate_percent != 0.0:
        # Very rough estimation: shock existing debt service up
        multiplier = 1 + (shock_rate_percent / 100.0)
        app_input.financials.existing_debt_service *= multiplier
        
    # Re-run pipeline for simulation
    metrics = calculate_metrics(app_input)
    scoring = calculate_score(app_input, metrics)
    
    context = {
        "client": app_input.client.model_dump(),
        "metrics": metrics.model_dump(),
        "scoring": scoring.model_dump()
    }
    
    # Generate new CAM
    cam_markdown = generate_cam(context)
    
    return CAMResponse(
        application_id=app_id,
        status="COMPLETED_SIMULATION",
        metrics=metrics,
        scoring=scoring,
        cam_markdown=cam_markdown
    )
