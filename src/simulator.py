import random
import time
import numpy as np
import pandas as pd
from datetime import datetime

class SystemSimulator:
    """
    Simulates a server's vital signs: CPU, Memory, Disk I/O, Temperature.
    modes:
        - 'normal': Stable, low noise.
        - 'degraded': Linear drift upwards (memory leak / cpu creep) + higher variance.
        - 'critical': Spikes, high variance, threshold breaches.
    """
    def __init__(self):
        self.mode = 'normal'
        self.step_count = 0
        # Base lines
        self.cpu_base = 15.0
        self.mem_base = 30.0
        self.disk_base = 10.0
        self.temp_base = 45.0
        
    def set_mode(self, mode):
        if mode in ['normal', 'degraded', 'critical']:
            self.mode = mode
            # Reset step count on mode switch to make patterns clearer in demo
            self.step_count = 0
    
    def get_next_tick(self):
        self.step_count += 1
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Noise levels
        if self.mode == 'normal':
            cpu_noise = np.random.normal(0, 2)
            mem_noise = np.random.normal(0, 1)
            disk_noise = np.random.normal(0, 5)
            temp_noise = np.random.normal(0, 1.5)
            
            cpu = self.cpu_base + cpu_noise
            mem = self.mem_base + mem_noise
            disk = max(0, self.disk_base + disk_noise)
            temp = self.temp_base + temp_noise
            
        elif self.mode == 'degraded':
            # Drift over time + higher noise
            drift = self.step_count * 0.5
            cpu_noise = np.random.normal(0, 5)
            mem_noise = np.random.normal(0, 3) 
            
            cpu = self.cpu_base + drift + cpu_noise
            mem = self.mem_base + (drift * 0.8) + mem_noise 
            disk = max(0, self.disk_base + np.random.normal(0, 15))
            temp = self.temp_base + (drift * 0.4) + np.random.normal(0, 3)
            
        elif self.mode == 'critical':
            # oscillating wild spikes
            spike = 30 * np.sin(self.step_count)
            cpu = 90 + np.random.normal(0, 10) + spike
            mem = 85 + np.random.normal(0, 5)
            disk = 200 + np.random.normal(0, 50)
            temp = 95 + np.random.normal(0, 5)

        # Clipping to realistic bounds
        data = {
            "timestamp": timestamp,
            "cpu_usage": float(np.clip(cpu, 0, 100)),
            "memory_usage": float(np.clip(mem, 0, 100)),
            "disk_io": float(max(0, disk)),
            "temperature": float(np.clip(temp, 20, 120)),
            "mode": self.mode
        }
        return data

if __name__ == "__main__":
    # Test
    sim = SystemSimulator()
    print("Normal:")
    for _ in range(3): print(sim.get_next_tick())
    
    sim.set_mode('degraded')
    print("\nDegraded:")
    for _ in range(3): print(sim.get_next_tick())
