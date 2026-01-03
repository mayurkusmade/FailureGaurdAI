# FailureGuardAI - Demo Script 🎬

**Objective**: Convince the evaluator that this system is ready for production deployment in < 3 minutes.

---

## Phase 1: The "Healthy" State (0:00 - 0:45)
**Action**: 
1. Run `streamlit run app.py`
2. Ensure Admin Panel -> Simulation Mode is **Normal**.
3. Click **Start/Stop Monitoring**.

**Narration**:
> "We are currently monitoring a simulated data center server in real-time. As you can see, the **Risk Index** is stable near 0. The green banner confirms 'System Healthy'. Our Isolation Forest model is continuously validating incoming telemetry against the learned baseline."

**Visuals**:
- Green "SYSTEM HEALTHY" banner.
- Stable charts.
- Low Risk Score (< 20).

---

## Phase 2: The "Silent Killer" - Degradation (0:45 - 1:30)
**Action**:
1. Go to Admin Panel.
2. Select **Degraded** Mode. Wait ~10 seconds.

**Narration**:
> "Now, I'm injecting a subtle memory leak and linear CPU drift—the kind of silent killer traditional thresholds miss. Watch the Risk Index."

**Visuals**:
- Risk Index starts climbing (30 -> 50 -> 60).
- Banner turns **YELLOW**: "WARNING".
- Explainability Panel shows: "Statistical Anomaly Detected".

> "The system has detected a deviation from the norm long before a hard failure occurred. It's now in a Warning state, alerting operators to investigate."

---

## Phase 3: Critical Failure & Prevention (1:30 - 2:30)
**Action**:
1. Select **Critical** Mode.
2. Wait for the Risk Index to hit > 75. 
3. **AUDIO ALARM SHOULD SOUND**.

**Narration**:
> "Suddenly, we have a thermal runaway event. The Risk Index spikes to 100. The system triggers a CRITICAL alert and sounds the physical alarm to ensure immediate attention."

**Action**:
1. Click **ACK ALARM** button in sidebar to stop the noise.
2. Point to the **AI Explainability** section.

**Narration**:
> "I've acknowledged the alarm. Looking at the AI Diagnostics, we see exactly why: 'Temperature > 90C' combined with a '98% Failure Probability'. This isn't a black box; it's actionable intelligence."

---

## Phase 4: Recovery (2:30 - 3:00)
**Action**:
1. Select **Normal** Mode again.
2. Watch everything return to Green.

**Narration**:
> "We've mitigated the issue. The system auto-resolves the alert only after stability is confirmed, preventing alarm fatigue. This is FailureGuardAI: Predictive, Explainable, and Robust."

---
**End of Demo**
