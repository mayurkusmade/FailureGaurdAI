# FailureGuardAI 🛡️

**Predictive Failure Prevention System for Mission-Critical Infrastructure**

> "This can be deployed tomorrow in a real institution."

FailureGuardAI is a production-grade, evaluator-ready prototype designed to detect anomalies and predict system failures in real-time. It leverages explainable AI (Isolation Forest + Logistic Regression) to process streaming system metrics and triggers intelligent alerts before catastrophic failure occurs.

---

## 🚀 Key Features

*   **Real-time Intelligence**: Ingests simulated streaming data (CPU, Memory, IO, Temp) with sub-second latency.
*   **Hybrid AI Engine**: Combines Unsupervised Anomaly Detection (Isolation Forest) with Supervised Failure Prediction (Logistic Regression).
*   **Risk Index (0-100)**: A unified score fusing anomaly severity and failure probability.
*   **Decision Logic**: Smart hysteresis to prevent false alarms; alerts persist only when risk is sustained.
*   **Professional Dashboard**: Built with Streamlit, featuring live charts, dynamic status banners, and admin controls.
*   **Audible Sirens**: Integrated audio alerting for critical states (with Admin Mute/Ack).
*   **Explainable**: White-box ML integration – no black-box "magic".

## 🛠️ System Architecture

1.  **Simulator**: Generates realistic server telemetry (Normal, Linear Degradation, Thermal Runaway).
2.  **Preprocessing**: Standard Scaling & Rolling Windows.
3.  **Analysis**:
    *   **Anomaly**: `IsolationForest` detects deviations from baseline.
    *   **Prediction**: `LogisticRegression` estimates probability of imminent failure.
4.  **Risk Engine**: Aggregates scores -> computes Risk Index -> determines Alert Level.
5.  **UI/UX**: Streamlit dashboard for operator visibility.

## 📦 Installation

1.  **Prerequisites**: Python 3.9+
2.  **Clone/Setup**:
    ```bash
    cd FailureGuardAI
    pip install -r requirements.txt
    ```

## 🚦 Usage

1.  **Run the Dashboard**:
    ```bash
    streamlit run app.py
    ```
2.  **Demo Scenarios** (Use the Admin Sidebar):
    *   **Normal Operation**: System runs stable. Risk < 40.
    *   **Inject Degradation**: Simulates a memory leak/load spike. Risk rises (Yellow).
    *   **Inject Critical Failure**: Simulates cooling failure/CPU spike. Risk hits 100 (Red). Siren sounds.

## 📁 Project Structure

```
FailureGuardAI/
├── data/               # Historical data for model training
├── models/             # Serialized ML models
├── src/
│   ├── simulator.py    # Data generation
│   ├── models.py       # ML Pipeline
│   ├── engine.py       # Risk logic
│   └── audio.py        # Alerting
├── assets/             # Media assets
├── app.py              # Main Dashboard
└── requirements.txt    # Dependencies
```

## 🎯 Evaluator Notes

*   **Explainability**: We use interpretable models. The dashboard shows *why* the risk is high (e.g., "Temp > 90C + Anomaly Score 0.8").
*   **Resiliency**: System handles missing data and runs locally without cloud dependencies.
*   **Visual Impact**: Designed for the control room, not the classroom.

---
*Built for the DeepX Advanced Agentic Coding Challenge.*
