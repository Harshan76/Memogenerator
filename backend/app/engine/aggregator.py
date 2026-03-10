from app.schemas.application import ApplicationInput, Metrics, Scoring, Explainability
from app.engine.ml_models import fraud_detector
from app.engine.rules import evaluate_five_cs

def calculate_score(data: ApplicationInput, metrics: Metrics) -> Scoring:
    score = 500
    positives = []
    negatives = []

    # 1. Capacity (DSCR)
    if metrics.dscr > 1.5:
        score += 150
        positives.append(f"Strong DSCR (> 1.5): {metrics.dscr}")
    elif metrics.dscr > 1.25:
        score += 75
        positives.append(f"Adequate DSCR (> 1.25): {metrics.dscr}")
    else:
        score -= 100
        negatives.append(f"Weak DSCR (< 1.25): {metrics.dscr}")

    # 2. Capital (D/E)
    if metrics.debt_to_equity < 1.0:
        score += 150
        positives.append(f"Low Leverage (D/E < 1.0): {metrics.debt_to_equity}")
    elif metrics.debt_to_equity < 2.0:
        score += 75
        positives.append(f"Acceptable Leverage (D/E < 2.0): {metrics.debt_to_equity}")
    else:
        score -= 50
        negatives.append(f"High Leverage (D/E > 2.0): {metrics.debt_to_equity}")

    # 3. Business Profile / Character
    if data.client.years_active >= 5:
        score += 100
        positives.append(f"Established Business ({data.client.years_active} years)")
    else:
        negatives.append(f"Young Business (< 5 years)")
    
    # 4. Collateral / LTV
    if metrics.ltv <= 0.7:
        score += 100
        positives.append(f"Strong Collateral (LTV <= 70%): {int(metrics.ltv*100) if metrics.ltv != 999.0 else 'N/A'}%")
    elif metrics.ltv > 0.85:
        score -= 50
        negatives.append(f"Weak Collateral (LTV > 85%): {int(metrics.ltv*100) if metrics.ltv != 999.0 else 'N/A'}%")

    # 4.5 Liquidity (Current Ratio)
    if metrics.current_ratio >= 1.5:
        score += 50
        positives.append(f"Healthy Liquidity (Current Ratio >= 1.5): {metrics.current_ratio}")
    elif metrics.current_ratio < 1.0:
        score -= 50
        negatives.append(f"Weak Liquidity (Current Ratio < 1.0): {metrics.current_ratio}")

    # 5. ML Anomaly Check
    anomaly = fraud_detector.is_anomaly(metrics.dscr, metrics.debt_to_equity, metrics.ltv)
    if anomaly:
        score -= 200
        negatives.append("ML Anomaly Detected: Financial metrics represent a statistical outlier compared to peer group.")

    # Cap score
    score = min(max(int(score), 0), 1000)

    # Determine Tier & Recommendation
    if score >= 800:
        tier = "Prime"
        recommendation = "Approve"
    elif score >= 600:
        tier = "Standard"
        recommendation = "Review"
    else:
        tier = "Sub-Prime"
        recommendation = "Decline"

    if anomaly and recommendation == "Approve":
        recommendation = "Review (Anomaly Flagged)"

    return Scoring(
        final_score=score,
        tier=tier,
        recommendation=recommendation,
        fraud_anomaly_detected=anomaly,
        explainability=Explainability(positives=positives, negatives=negatives)
    )
