import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
import plotly.graph_objects as go
import requests
import shutil
import os
from src.simulator import SystemSimulator
from src.models import MLPipeline
from src.engine import RiskEngine
from src.audio import AudioAlerter

# Ensure data directory exists for logging
if not os.path.exists("data"):
    os.makedirs("data")


# Page Config
st.set_page_config(
    page_title="FailureGuardAI Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS Styling for Premium Look ---
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
    }
    .metric-card {
        background-color: #262730;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #41424b;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .stMetric {
        font-family: 'Inter', sans-serif;
    }
    .status-banner {
        padding: 15px;
        border-radius: 8px;
        text-align: center;
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
    }
    .status-normal { background-color: #28a745; color: white; }
    .status-warning { background-color: #ffc107; color: black; }
    .status-critical { background-color: #dc3545; color: white; animation: blink 1s infinite; }
    
    @keyframes blink {
        50% { opacity: 0.6; }
    }
</style>
""", unsafe_allow_html=True)

# --- State Initialization ---
if 'simulator' not in st.session_state:
    st.session_state.simulator = SystemSimulator()
if 'ml_pipeline' not in st.session_state:
    ml = MLPipeline()
    # ml.train() # REMOVED: models.py now handles load/train on first predict
    st.session_state.ml_pipeline = ml
if 'risk_engine' not in st.session_state:
    st.session_state.risk_engine = RiskEngine()
if 'audio_alerter' not in st.session_state:
    st.session_state.audio_alerter = AudioAlerter()
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['timestamp', 'cpu', 'mem', 'disk', 'temp', 'risk', 'anomaly', 'prob'])
if 'running' not in st.session_state:
    st.session_state.running = False
if 'data_saved' not in st.session_state:
    st.session_state.data_saved = False

# --- Helper Functions ---
def transfer_data():
    """Simulates the 'Rescue' operation downloading data from the burning server"""
    try:
        if st.session_state.data_saved: return
        
        url = "http://localhost:5000/backup"
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            dest_path = os.path.join(os.getcwd(), "SAVED_DATA_VAULT")
            if not os.path.exists(dest_path): os.makedirs(dest_path)
            
            with open(os.path.join(dest_path, "secure_db_backup.txt"), 'wb') as f:
                response.raw.decode_content = True
                shutil.copyfileobj(response.raw, f)
            
            st.session_state.data_saved = True
            st.toast("🚀 DATA RESCUED SUCCESSFULLY! Saved to /SAVED_DATA_VAULT", icon="💾")
    except Exception as e:
        st.error(f"Backup Failed: {e}")

def update_state(mode_selection):
    # 1. Get Data Source
    if mode_selection == "Live Target (Institution App)":
        # REAL MODE
        try:
            r = requests.get("http://localhost:5000/status", timeout=0.5)
            server_data = r.json()
            users = server_data.get("active_users", 0)
            status_str = server_data.get("status", "HEALTHY")
            
    # Map 'users' (0-8) to 'cpu' (15-100)
            # 0->10, 1->20, ... 8->100
            base_cpu = 10
            if users > 0: base_cpu += (users * 11.25) # Scale to reach ~100 at 8
            mapped_cpu = base_cpu + np.random.normal(0, 1) 
            
            if mapped_cpu > 100: mapped_cpu = 100

            
            # Map Temp
            mapped_temp = 45 + (users * 9) + np.random.normal(0, 0.5)
            
            # Anomaly/Risk Calculation based on Real State
            # New Limit: 8 Users
            if users >= 6:
                anom_score = 0.85
                fail_prob = 0.9 if users >= 8 else 0.4
            else:
                anom_score = 0.1
                fail_prob = 0.05
                
            # Trigger Rescue if Critical
            if users >= 8:
                transfer_data()
                
            data = {
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'cpu_usage': mapped_cpu,
                'memory_usage': 30 + (users * 8),
                'disk_io': 10 + (users * 50) if users >= 8 else 10,
                'temperature': mapped_temp,
                'mode': 'live',
                'real_users': users # Pass this through
            }
            
        except Exception:
            # Server down or unreachable
            data = {
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'cpu_usage': 0, 'memory_usage': 0, 'disk_io': 0, 'temperature': 0,
                'mode': 'offline', 'real_users': -1
            }
            anom_score, fail_prob = 0, 0
            
    else:
        # SIMULATION MODE (Old way)
        data = st.session_state.simulator.get_next_tick()
        anom_score, fail_prob = st.session_state.ml_pipeline.predict(data)

    # 3. Risk Engine (Common)
    if mode_selection == "Live Target (Institution App)":
        # Override risk engine for the demo to be very responsive
        if data['real_users'] >= 8:
            risk_state = {'risk_index': 100, 'status': 'CRITICAL', 'alert_active': True}
        elif data['real_users'] >= 6: # Warning at 6/7
            risk_state = {'risk_index': 75, 'status': 'WARNING', 'alert_active': False}
        elif data['real_users'] == -1:
             risk_state = {'risk_index': 0, 'status': 'OFFLINE', 'alert_active': False}
        else:
            risk_state = {'risk_index': data['real_users'] * 8, 'status': 'NORMAL', 'alert_active': False}
        
        # Sync Audio
        if risk_state['alert_active']:
            st.session_state.audio_alerter.start_alarm()
        else:
            st.session_state.audio_alerter.stop_alarm()
            
    else:
        # Original Logic
        risk_state = st.session_state.risk_engine.process_tick(anom_score, fail_prob)
        if risk_state['alert_active']: st.session_state.audio_alerter.start_alarm()
        else: st.session_state.audio_alerter.stop_alarm()
        
    # 5. Update History
    new_row = {
        'timestamp': data['timestamp'],
        'cpu': data['cpu_usage'],
        'mem': data['memory_usage'],
        'disk': data['disk_io'],
        'temp': data['temperature'],
        'risk': risk_state['risk_index'],
        'anomaly': anom_score,
        'prob': fail_prob
    }
    
    st.session_state.history = pd.concat([
        st.session_state.history, 
        pd.DataFrame([new_row])
    ]).tail(50)
    
    # Log to CSV for persistence
    log_file = os.path.join("data", "telemetry.csv")
    new_df = pd.DataFrame([new_row])
    if not os.path.exists(log_file):
        new_df.to_csv(log_file, index=False)
    else:
        new_df.to_csv(log_file, mode='a', header=False, index=False)
    
    return risk_state, data.get('real_users', 0)

# --- Sidebar Controls ---
with st.sidebar:
    st.header("⚙️ Admin Control Panel")
    
    # Simulation/Live Toggle
    st.subheader("Data Source")
    source = st.radio("Connect To:", ["Simulation Mode", "Live Target (Institution App)"])
    
    if source == "Simulation Mode":
        st.subheader("Simulation State")
        mode = st.radio("Inject Condition:", ["Normal", "Degraded", "Critical"], index=0)
        current_mode = mode.lower()
        if st.session_state.simulator.mode != current_mode:
            st.session_state.simulator.set_mode(current_mode)
            st.toast(f"Switched to {mode} Mode", icon="🔄")
            
    else:
        # Live Controls
        st.subheader("Live Stress Test ⚡")
        c1, c2 = st.columns(2)
        if c1.button("Add User (+1)", type="primary"):
            try: 
                requests.post("http://localhost:5000/login", timeout=0.2)
                # Force immediate update
                update_state(source)
                st.rerun()
            except: st.error("Server Offline")
            
        if c2.button("Remove User"):
            try: 
                requests.post("http://localhost:5000/logout", timeout=0.2)
                update_state(source)
                st.rerun()
            except: st.error("Server Offline")
            
        if st.button("RESET SERVER"):
            requests.post("http://localhost:5000/reset")
            st.session_state.data_saved = False
            update_state(source)
            st.rerun()

    st.divider()
    
    # Alert Controls
    st.subheader("Alert Management")
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        if st.button("ACK ALARM", type="primary", use_container_width=True):
            st.session_state.risk_engine.acknowledge_alert()
            st.session_state.audio_alerter.stop_alarm()
            st.toast("Alarm Acknowledged", icon="✅")
            
    with col_a2:
        is_muted = st.toggle("Mute Audio", value=False)
        st.session_state.audio_alerter.mute(is_muted)
        
    if st.button("Reset System", use_container_width=True):
        st.session_state.risk_engine.reset()
        st.session_state.history = st.session_state.history.iloc[0:0]
        st.rerun()

    st.divider()
    st.caption("FailureGuardAI v1.0 connected")

# --- Main Dashboard ---
st.title("🛡️ FailureGuardAI Monitor")

# Run Control
if st.button("⏯️ Start/Stop Monitoring"):
    st.session_state.running = not st.session_state.running

if st.session_state.running:
    risk_state, real_users = update_state(source)
    time.sleep(1) # Live Loop Delay
    st.rerun()
else:
    # If not running, just show last state or empty
    if not st.session_state.history.empty:
        # Re-calc risk state from last row? No, just use engine state
        risk_index = st.session_state.history.iloc[-1]['risk']
        status = st.session_state.risk_engine.status
    else:
        risk_index = 0
        status = "NORMAL"

    risk_state = {
        'risk_index': risk_index,
        'status': status
    }


# 1. Status Banner
status = risk_state['status']
if status == "NORMAL":
    banner_class = "status-normal"
    banner_text = "SYSTEM HEALTHY - NORMAL OPERATIONS"
elif status == "WARNING":
    banner_class = "status-warning"
    banner_text = "⚠️ WARNING: NON-STANDARD BEHAVIOR DETECTED"
else:
    banner_class = "status-critical"
    banner_text = "🚨 CRITICAL FAILURE IMMINENT - ACTION REQUIRED"

st.markdown(f'<div class="status-banner {banner_class}">{banner_text}</div>', unsafe_allow_html=True)

# 2. Key Metrics Row
if not st.session_state.history.empty:
    last_row = st.session_state.history.iloc[-1]
    prev_row = st.session_state.history.iloc[-2] if len(st.session_state.history) > 1 else last_row
    
    c1, c2, c3, c4, c5 = st.columns(5)
    
    c1.metric("Risk Index", f"{last_row['risk']:.1f}", delta=f"{last_row['risk']-prev_row['risk']:.1f}", delta_color="inverse")
    c2.metric("CPU Load", f"{last_row['cpu']:.1f}%", delta=f"{last_row['cpu']-prev_row['cpu']:.1f}%", delta_color="inverse")
    c3.metric("Memory", f"{last_row['mem']:.1f}%", delta=f"{last_row['mem']-prev_row['mem']:.1f}%", delta_color="inverse")
    c4.metric("Disk I/O", f"{last_row['disk']:.0f} MB/s", delta=f"{last_row['disk']-prev_row['disk']:.0f}", delta_color="inverse")
    c5.metric("Temp", f"{last_row['temp']:.1f}°C", delta=f"{last_row['temp']-prev_row['temp']:.1f}", delta_color="inverse")

# 3. Live Charts
st.subheader("Real-Time Telemetry & AI Analysis")
tab1, tab2 = st.tabs(["System Metrics", "AI Diagnostics"])

with tab1:
    if not st.session_state.history.empty:
        chart_data = st.session_state.history[['timestamp', 'cpu', 'mem', 'temp']].set_index('timestamp')
        st.line_chart(chart_data)

with tab2:
    if not st.session_state.history.empty:
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.markdown("#### Anomaly Score (Isolation Forest)")
            st.line_chart(st.session_state.history[['timestamp', 'anomaly']].set_index('timestamp'), color="#ffaa00")
        with col_d2:
            st.markdown("#### Failure Probability (Logistic Regression)")
            st.line_chart(st.session_state.history[['timestamp', 'prob']].set_index('timestamp'), color="#ff0000")

# 4. Explainability Section
with st.expander("🔍 AI Explainability Engine", expanded=True):
    if not st.session_state.history.empty:
        row = st.session_state.history.iloc[-1]
        st.write(f"**Current Analysis at {row['timestamp']}:**")
        
        reasons = []
        if row['cpu'] > 80: reasons.append(f"CPU Usage is critically high ({row['cpu']:.1f}%)")
        if row['temp'] > 90: reasons.append(f"Temperature is near thermal limit ({row['temp']:.1f}°C)")
        if row['anomaly'] > 0.6: reasons.append(f"Statistical Anomaly Detected (Score: {row['anomaly']:.2f})")
        if row['prob'] > 0.5: reasons.append(f"Model predicts >50% chance of failure")
        
        if not reasons:
            st.success("Analysis: System behavior is within learned normal parameters.")
        else:
            for r in reasons:
                st.warning(f"• {r}")
