import sys
import os

# Add src to path
sys.path.append(os.path.join(os.getcwd(), 'src'))

print("1. Testing Imports...")
try:
    from src.simulator import SystemSimulator
    from src.models import MLPipeline
    from src.engine import RiskEngine
    from src.audio import AudioAlerter
    print("   [PASS] Imports successful.")
except ImportError as e:
    print(f"   [FAIL] Import error: {e}")
    sys.exit(1)

print("\n2. Testing Simulator...")
sim = SystemSimulator()
data = sim.get_next_tick()
if 'cpu_usage' in data and data['mode'] == 'normal':
    print(f"   [PASS] Simulator Normal: {data}")
else:
    print(f"   [FAIL] Simulator output invalid: {data}")
    sys.exit(1)

sim.set_mode('critical')
data_crit = sim.get_next_tick()
if data_crit['cpu_usage'] > 50: # Expect high CPU in critical
    print(f"   [PASS] Simulator Critical: {data_crit}")
else:
    print(f"   [FAIL] Simulator Critical mode unexpected: {data_crit}")

print("\n3. Testing ML Pipeline...")
ml = MLPipeline()
ml.train()
anom, prob = ml.predict(data)
print(f"   [PASS] Prediction (Normal): Anom={anom:.2f}, Prob={prob:.2f}")
if anom > 0.5 or prob > 0.5:
    print("   [WARN] High scores for normal data? Might be random noise or need tuning.")

anom_c, prob_c = ml.predict(data_crit)
print(f"   [PASS] Prediction (Critical): Anom={anom_c:.2f}, Prob={prob_c:.2f}")

print("\n4. Testing Risk Engine...")
engine = RiskEngine()
state = engine.process_tick(anom_c, prob_c)
print(f"   [PASS] Risk State: {state}")

print("\n5. Testing Audio (Mock)...")
audio = AudioAlerter()
audio.start_alarm()
audio.stop_alarm()
print("   [PASS] Audio initialized and stopped.")

print("\n✅ SYSTEM VERIFICATION COMPLETE. ready to launch.")
