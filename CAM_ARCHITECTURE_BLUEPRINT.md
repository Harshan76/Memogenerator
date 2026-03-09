# AI Credit Appraisal Memo (CAM) Generator 
## Architecture & Implementation Blueprint

**Prepared By:** Senior AI Architect / Virtual CTO  
**Target:** 48-Hour Hackathon Prototype  
**Objective:** Deliver a highly functional, visually impressive, and technically sound AI-powered Credit Appraisal system that eliminates manual CAM preparation via a Hybrid ML + Rule-based engine.

---

### 1. System Architecture
A decoupled modern web application architecture designed for rapid iteration, separation of concerns, and high prototype performance.

*   **Frontend (Presentation Layer):** A slick, responsive Single Page Application (SPA) for the loan officer dashboard, data input, and interactive CAM review.
*   **Backend (Orchestration & API):** A rapid-development REST API handling business logic, authentication, and state management.
*   **AI/Decision Engine (Microservice/Module):** A dedicated Python module encapsulating financial math, risk scoring rules, ML anomaly detection, and LLM text generation.
*   **Database (Persistence):** A flexible relational DB utilizing JSON fields to store unstructured financial payloads rapidly without complex schema migrations.

### 2. Tech Stack Recommendation
*Chosen for speed of development, impressive UI out-of-the-box, and robust python ML ecosystem.*

*   **Frontend:** **Next.js (React)** + **Tailwind CSS** + **Recharts** (for interactive risk/financial charts) + **Shadcn UI** (for premium fintech-looking components instantly).
*   **Backend:** **FastAPI (Python)**. Async out of the box, auto-generates Swagger/OpenAPI docs (judges love this), and seamlessly integrates with Python data science libraries.
*   **Database:** **Supabase (PostgreSQL)**. Provides an instant cloud database; we will use standard ORM (SQLAlchemy) but leverage `JSONB` columns for financial data flexibility.
*   **AI/ML Layer:** 
    *   **Scikit-Learn:** For the anomaly detection model (Isolation Forest).
    *   **Pandas:** For rapid vectorized financial ratio calculations.
    *   **LLM API:** **Groq (Llama-3)** or **OpenAI (GPT-4o-mini)**. Groq is recommended for hackathons due to its ultra-low latency, making the CAM generation feel "instant".

### 3. Folder Structure
```text
cam-generator/
│
├── frontend/                  # Next.js Application
│   ├── src/
│   │   ├── components/        # Reusable UI (Charts, Metrics Cards, CAM Viewer)
│   │   ├── app/               # App Router pages (Dashboard, Upload, Review)
│   │   └── lib/               # API clients, UI utils
│   └── package.json
│
├── backend/                   # FastAPI Backend
│   ├── app/
│   │   ├── api/               # Router endpoints (e.g., /analyze, /cam)
│   │   ├── core/              # Config (ENV vars, Security)
│   │   ├── db/                # SQLAlchemy models and connection DB
│   │   ├── schemas/           # Pydantic models (Input/Output validation)
│   │   └── engine/            # The Brains of the application
│   │       ├── rules.py       # Rule-based 5C's & DSCR logic
│   │       ├── ml_models.py   # Scikit-learn models (Fraud/Anomaly)
│   │       ├── llm_gen.py     # Prompts and LLM orchestration
│   │       └── aggregator.py  # Combines Rules + ML into final score
│   ├── requirements.txt
│   └── main.py
│
├── data/                      # Mock datasets for ML training and demos
└── README.md
```

### 4. Database Schema (Targeting PostgreSQL)
Keep it normalized but flexible.
*   **`clients`**: `id` (UUID), `company_name`, `industry`, `incorporation_year`, `kyc_status`.
*   **`applications`**: `id` (UUID), `client_id` (FK), `loan_amount`, `tenor_months`, `purpose`, `status` (PENDING, APPROVED, REJECTED, REVIEW).
*   **`financial_data`**: `id`, `application_id` (FK), `year`, `raw_data` (JSONB - contains revenue, ebitda, debt, etc.).
*   **`assessments`**: `id`, `application_id` (FK), `final_score`, `risk_tier`, `five_cs_breakdown` (JSONB), `fraud_flag` (Boolean), `cam_narrative` (Text), `created_at`.

### 5. AI Pipeline Design
1.  **Ingestion:** User uploads financials (via form or mock CSV). FastAPI validates payload via Pydantic.
2.  **Rule Engine Processing:** Pandas calculates heavy financial metrics (DSCR, D/E, Current Ratio, LTV).
3.  **ML Pre-Processing & Inference:** Financial vectors are passed to a pre-trained `IsolationForest` to detect statistical anomalies compared to peer companies.
4.  **Score Aggregation:** The Risk Scoring logic combines the Rule Base and ML output.
5.  **LLM Synthesizer:** Structured context (Ratios, Scores, Fraud Flags, Industry) is injected into a strict prompt template. The LLM returns a professional, conversational CAM narrative.

### 6. Risk Scoring Logic (Hybrid Model)
Total possible score is **1000**.
*   **Financial Health (Max 450 pts):**
    *   DSCR > 1.25 (150 pts), > 1.0 (75 pts).
    *   Debt-to-Equity < 2.0 (150 pts), < 3.0 (75 pts).
    *   Current Ratio > 1.5 (150 pts).
*   **Business Profile (Max 350 pts):**
    *   Years in business > 5 (150 pts).
    *   Industry Risk (Low risk = 100 pts, High risk = 0 pts).
    *   Collateral LTV < 70% (100 pts).
*   **ML Adjuster (+/- 200 pts):**
    *   If `IsolationForest` returns `outlier=True`, penalize **-200 points** and flag for manual review.
*   **Risk Tiers:**
    *   `800 - 1000`: **Prime** (Eligible for Auto-Approval)
    *   `600 - 799`: **Standard** (Requires Officer Review)
    *   `< 600`: **Sub-Prime** (Auto-Decline/High Risk)

### 7. Five C’s Evaluation Engine Logic
The engine explicitly calculates components for the CAM report:
1.  **Character:** Derived from years in business and historical default flags (Boolean).
2.  **Capacity:** Heavily weighted to operating cash flow vs. debt service (DSCR metric).
3.  **Capital:** Derived from net worth and promoters' equity percentage.
4.  **Collateral:** Loan-to-Value calculation based on uploaded asset valuations.
5.  **Conditions:** Macro-economic overlay based on a static dictionary of `[Industry -> Outlook Score]`.

### 8. Loan Recommendation Engine Logic
A decision matrix that interprets the Score and Capacity:
*   **Scenario A:** Score > 800 & DSCR > 1.25 -> *Output: "Recommend Approval at requested terms."*
*   **Scenario B:** Score > 600 & DSCR < 1.0 -> *Output: "Recommend conditional approval: Reduce principal by X% to achieve 1.25 DSCR minimum."*
*   **Scenario C:** Score < 600 OR Fraud Flag == True -> *Output: "Decline: Risk parameters breached."*

### 9. Fraud Detection Logic
*   **Statistical/ML:** An `IsolationForest` trained on mock peer data (e.g., typical Tech SME margins). If a company claims 90% net margins in retail, it isolates them as an anomaly.
*   **Rule-Based:** Benford's Law analysis on the provided general ledger or raw financials (evaluates the distribution of the first digit of reported numbers).

### 10. Explainable AI Mechanism (Critical for Fintech)
Credit decisions cannot be black boxes.
*   **Reason Codes:** The Aggregator returns arrays of `positive_drivers` and `negative_drivers`.
*   **UI Implementation:** A "Waterfall Chart" in the frontend. It starts at a base score of 500, shows green bars added for "Strong DSCR (+150)", and red bars subtracted for "High LTV (-50)", ending at the final score.
*   **LLM Hallucination Prevention:** The LLM is *specifically instructed* to only narrate the math, not invent calculations.

### 11. CAM Report Generation Template (LLM Prompt Structure)
The backend passes this to the LLM:
```text
You are an expert Credit Risk Officer. Write a concise Credit Appraisal Memo (CAM) based ONLY on the following JSON data. Do not make up numbers.
Data: {dscr: 1.4, score: 750, industry: "Manufacturing", fraud_flag: false, ltv: 0.65}

Structure the output in Markdown:
# Executive Summary
# Financial Analysis (Capacity & Capital)
# Risk Mitigants (Collateral & Conditions)
# Final Recommendation
```

### 12. Scenario Simulation Logic (Stress Testing - The "Wow" Factor)
*   **The Feature:** Sliders on the UI for "Interest Rate Stress (+2%)" or "Revenue Shock (-20%)".
*   **The Logic:** Moving the slider hits the `/api/v1/simulate` endpoint. The Python engine applies the shock delta to the `financial_data`, recalculates DSCR, and returns the *new* Risk Score instantly.
*   **Judges Impact:** Demonstrates dynamic risk tracking rather than a static PDF.

### 13. Compliance Checking Logic
*   **KYC/AML Sandbox:** A simple lookup against a mock "Sanctions Watchlist" `.json` file during Ingestion.
*   **Concentration Risk:** Hard rule check: If approving this loan pushes the mock bank's portfolio over 15% exposure to a specific industry, flag as "Concentration Limit Breach".

### 14. Security and Privacy Layer
*   **Auth:** Simple JWT based authentication for the loan officer dashboard.
*   **PII Masking:** Before sending data to the LLM (OpenAI/Groq API), sensitive identifiers (Tax IDs, exact addresses) are stripped or hashed to ensure data privacy (GDPR/CCPA compliant concept).

### 15. Deployment Strategy (Hackathon friendly)
*   **Frontend:** Deploy Next.js to **Vercel** (connects directly to GitHub repo, instant CI/CD).
*   **Backend:** Containerize FastAPI using Docker and deploy to **Render.com** or **Railway.app**.
*   **Database:** Use **Supabase** free tier.

### 16. API Structure (FastAPI endpoints)
*   `POST /api/v1/auth/login` -> Returns JWT token.
*   `POST /api/v1/applications/analyze` -> Uploads JSON -> Triggers Engine -> Returns ID.
*   `GET /api/v1/applications/{app_id}/cam` -> Retrieves the scored data and LLM narrative.
*   `POST /api/v1/applications/{app_id}/simulate` -> Takes shock parameters, returns updated metrics.

### 17. Sample Input JSON (`POST /analyze`)
```json
{
  "client": {
    "company_name": "Stark Industries LLC",
    "industry": "Defense & Technology",
    "years_active": 12,
    "kyc_cleared": true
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
```

### 18. Sample Output JSON (`GET /cam`)
```json
{
  "application_id": "uuid-1234",
  "status": "COMPLETED",
  "metrics": {
    "dscr": 2.5,
    "ltv": 0.83,
    "debt_to_equity": 0.5
  },
  "scoring": {
    "final_score": 820,
    "tier": "Prime",
    "recommendation": "Approve",
    "fraud_anomaly_detected": false,
    "explainability": {
      "positives": ["Exceptional DSCR (> 2.0)", "Strong Equity cushion"],
      "negatives": ["Collateral LTV is somewhat high (83%)"]
    }
  },
  "cam_markdown": "# Credit Appraisal Memo\n**Client:** Stark Industries LLC...\n## Executive Summary\n..."
}
```

### 19. UI Page Structure
*   **Page 1: Login** - Minimalist, dark-mode fintech login screen.
*   **Page 2: Pipeline Dashboard** - Data table showing pending applications. Status badges (Green = Prime, Red = High Risk, Yellow = Review).
*   **Page 3: Data Intake Form** - Form to manually input financials or paste JSON payload for rapid testing.
*   **Page 4: The CAM Workspace (Core Screen)**
    *   *Header:* Client Name, Final Score (Big colored number), Recommendation Badge.
    *   *Left Panel:* Radar Chart of the 5 C's. Waterfall chart explaining the score (Explainable AI).
    *   *Center Panel:* The Generated CAM Report (Markdown rendered nicely), with an "Export to PDF" button.
    *   *Right Panel:* **Stress Test Tool.** Sliders for interacting with the data, updating the Center/Left panels live.

### Failures & Mitigations (To present to judges)
1.  **Risk:** LLM Hallucinates incorrect financial numbers in the memo.
    *   **Mitigation:** The LLM is restricted to narrative generation based on context. The Python rule-engine handles 100% of the math.
2.  **Risk:** The Anomaly Detection ML model throws false positives for high-growth startups.
    *   **Mitigation:** The ML model only acts as a *penalty overlay (-200 pts max)*, not an outright veto. Human officers make the final call on flagged anomalies.
3.  **Risk:** API Timeout during demo due to LLM latency.
    *   **Mitigation:** Use Groq (Llama-3) which returns 800+ tokens per second. Implement a clean loading skeleton UI so the app looks responsive.

### Hackathon Phased Execution Plan
*   **Hours 1-6:** Repo setup, DB schema creation, build Pydantic models.
*   **Hours 6-18:** Build Python Rule Engine & ML Anomaly script. Generate mock training data.
*   **Hours 18-24:** Integrate LLM Prompting and wrap in FastAPI endpoints.
*   **Hours 24-40:** Build Next.js Dashboard & CAM Workspace using Shadcn & Recharts.
*   **Hours 40-48:** Testing, stress-slider integration, deployment, and rehearsing the demo pitch.
