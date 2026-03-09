import numpy as np
from sklearn.ensemble import IsolationForest

class FraudDetector:
    def __init__(self):
        # Initialize and mock-train the Isolation Forest
        self.model = IsolationForest(contamination=0.05, random_state=42)
        
        # Mock training data: [DSCR, D/E, LTV]
        # Normal ranges: DSCR (1.0-3.0), D/E (0.5-2.5), LTV (0.4-0.8)
        np.random.seed(42)
        normal_data = np.column_stack((
            np.random.uniform(1.0, 3.0, 100),
            np.random.uniform(0.5, 2.5, 100),
            np.random.uniform(0.4, 0.8, 100)
        ))
        
        # Anomaly data
        anomalies = np.column_stack((
            np.random.uniform(0.1, 0.5, 5),   # Too low DSCR
            np.random.uniform(5.0, 10.0, 5),  # Huge D/E
            np.random.uniform(1.0, 1.5, 5)    # LTV > 100%
        ))
        
        training_data = np.vstack((normal_data, anomalies))
        self.model.fit(training_data)

    def is_anomaly(self, dscr: float, debt_to_equity: float, ltv: float) -> bool:
        # Cap extreme values to prevent overflow warnings/errors in the model
        features = np.array([[
            min(dscr, 10.0), 
            min(debt_to_equity, 10.0), 
            min(ltv, 2.0)
        ]])
        prediction = self.model.predict(features)
        # Returns -1 for outliers, 1 for inliers
        return prediction[0] == -1

# Singleton instance for the API to use
fraud_detector = FraudDetector()
