from models import TelemetryData

class MLService:
    def __init__(self):
        # Baseline metrics for anomaly detection
        self.hr_baseline = 80
        self.hr_threshold = 120 # High HR could indicate panic or distress
        self.density_threshold = 500 # Max people per zone safely

    async def predict_risk(self, telemetry_list: list[TelemetryData], current_density: int) -> float:
        """
        Simulates Vertex AI time-series anomaly detection.
        Returns a risk score between 0.0 and 1.0.
        """
        if not telemetry_list:
            return 0.0
            
        avg_hr = sum(t.heart_rate for t in telemetry_list) / len(telemetry_list)
        
        # Ghost signal heuristics
        hr_risk = min(1.0, max(0.0, (avg_hr - self.hr_baseline) / (self.hr_threshold - self.hr_baseline)))
        density_risk = min(1.0, max(0.0, current_density / self.density_threshold))
        
        # Combine risks (e.g., high density + high HR = very high risk)
        combined_risk = (hr_risk * 0.6) + (density_risk * 0.4)
        
        # Simulating chain-reaction surge risk prediction
        if avg_hr > 110 and current_density > self.density_threshold * 0.8:
            combined_risk = max(combined_risk, 0.9)
            
        return combined_risk

    def generate_recommendations(self, risk_score: float, zone_id: str) -> list[str]:
        if risk_score > 0.8:
            return [
                "CRITICAL: Dispatch medical & security staff immediately.",
                f"Open emergency exits in {zone_id}.",
                "Redirect incoming crowd flow to adjacent zones."
            ]
        elif risk_score > 0.5:
            return [
                "WARNING: Monitor zone closely.",
                "Deploy additional stewards to guide traffic.",
                "Broadcast informational messaging to slow crowd influx."
            ]
        return ["Status Normal. No action required."]

ml_service = MLService()
