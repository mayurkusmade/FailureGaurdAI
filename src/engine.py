
class RiskEngine:
    def __init__(self):
        self.history = []
        self.status = "NORMAL" # NORMAL, WARNING, CRITICAL
        self.alert_active = False
        self.consecutive_high_risk_ticks = 0
        self.ack_status = False # True if admin acknowledged the alert
        
        # Thresholds
        self.warning_threshold = 40
        self.critical_threshold = 75
        self.persistence_ticks = 3 # How many ticks above threshold to trigger alert

    def calculate_risk_index(self, anomaly_score, risk_prob):
        """
        Combines anomaly score (0-1) and failure probability (0-1) into a 0-100 Risk Index.
        Formula: Weighted average favoring probability.
        """
        # Weighting: Probability is more actionable, Anomaly is an early warning.
        w_prob = 70
        w_anom = 30
        
        raw_score = (risk_prob * w_prob) + (anomaly_score * w_anom)
        
        # Boost score if both are high
        if risk_prob > 0.8 and anomaly_score > 0.8:
            raw_score += 10
            
        return min(100.0, max(0.0, raw_score))

    def process_tick(self, anomaly_score, risk_prob):
        risk_index = self.calculate_risk_index(anomaly_score, risk_prob)
        
        # Determine potential state
        if risk_index >= self.critical_threshold:
            potential_status = "CRITICAL"
        elif risk_index >= self.warning_threshold:
            potential_status = "WARNING"
        else:
            potential_status = "NORMAL"
            
        # Hysteresis / Persistence Logic
        if potential_status != "NORMAL":
            self.consecutive_high_risk_ticks += 1
        else:
            self.consecutive_high_risk_ticks = 0
            self.status = "NORMAL"
            self.alert_active = False # Auto-resolve if back to normal
            self.ack_status = False   # Reset ack

        # Trigger Transition
        if self.consecutive_high_risk_ticks >= self.persistence_ticks:
            if potential_status == "CRITICAL":
                self.status = "CRITICAL"
                self.alert_active = True
            elif potential_status == "WARNING" and self.status != "CRITICAL":
                # Don't downgrade Critical to Warning automatically unless manually reset, 
                # but for this simple version, let's allow dynamic switching or keep it simple.
                # Let's say we follow the data.
                self.status = "WARNING"
        
        return {
            "risk_index": risk_index,
            "status": self.status,
            "alert_active": self.alert_active and not self.ack_status # If acked, silent
        }

    def acknowledge_alert(self):
        self.ack_status = True
        
    def reset(self):
        self.status = "NORMAL"
        self.alert_active = False
        self.consecutive_high_risk_ticks = 0
        self.ack_status = False
