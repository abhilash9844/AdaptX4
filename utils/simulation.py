"""
Infrastructure Simulation Module
"""

import numpy as np
import time


class InfrastructureSimulator:
    """Simulates realistic infrastructure behavior for 4 phone servers."""
    
    def __init__(self, initial_servers=4):
        self.servers = max(1, min(4, initial_servers))
        self._workload = 50.0
        self._cpu = 50.0
        self._energy = self._calculate_energy(self.servers, self._cpu)
        self._temperature = 28.0
        self._time_step = 0
        self._trend_direction = 1
        self._trend_duration = 0
        self._base_workload = 50.0
        self._workload_amplitude = 25.0
        np.random.seed(int(time.time()) % 1000)
    
    def _calculate_energy(self, servers, cpu):
        """Calculate energy consumption."""
        base_energy = servers * 15.0
        cpu_energy = cpu * 0.8
        if cpu > 70:
            cpu_energy *= 1.0 + (cpu - 70) * 0.01
        total = base_energy + cpu_energy + np.random.normal(0, 0.5)
        return max(10.0, min(200.0, total))
    
    def _calculate_temperature(self, current_temp, energy):
        """Calculate temperature with thermal inertia."""
        target_temp = 22.0 + (energy * 0.008 * 15)
        temp_diff = target_temp - current_temp
        new_temp = current_temp + temp_diff * 0.1
        
        if new_temp > 27:
            new_temp -= 0.15 * (new_temp - 22) / 20
        
        new_temp += np.random.normal(0, 0.2)
        return max(20.0, min(55.0, new_temp))
    
    def _generate_workload_pattern(self):
        """Generate realistic workload pattern."""
        sin_component = np.sin(self._time_step * 0.05) * self._workload_amplitude * 0.5
        
        self._trend_duration += 1
        if self._trend_duration > np.random.randint(20, 50):
            self._trend_direction *= -1
            self._trend_duration = 0
            self._workload_amplitude = np.random.uniform(15, 35)
        
        trend = self._trend_direction * 0.3 * self._trend_duration
        target = self._base_workload + sin_component + trend + np.random.normal(0, 1.5)
        return max(10.0, min(95.0, target))
    
    def update(self):
        """Update simulation state."""
        self._time_step += 1
        
        target_workload = self._generate_workload_pattern()
        self._workload = 0.85 * self._workload + 0.15 * target_workload
        
        self._cpu = self._workload + np.random.normal(0, 2)
        self._cpu = max(5.0, min(98.0, self._cpu))
        
        self._energy = self._calculate_energy(self.servers, self._cpu)
        self._temperature = self._calculate_temperature(self._temperature, self._energy)
        
        return self.get_state()
    
    def get_state(self):
        """Get current state."""
        return {
            'servers': self.servers,
            'workload': round(self._workload, 2),
            'cpu': round(self._cpu, 2),
            'energy': round(self._energy, 2),
            'temperature': round(self._temperature, 2)
        }
    
    def set_servers(self, count):
        """Set number of active servers."""
        self.servers = max(1, min(4, count))
        self._energy = self._calculate_energy(self.servers, self._cpu)
    
    def inject_workload_spike(self, magnitude=20.0):
        """Inject a workload spike."""
        self._base_workload = min(85.0, self._base_workload + magnitude)
    
    def reduce_workload(self, magnitude=15.0):
        """Reduce workload."""
        self._base_workload = max(20.0, self._base_workload - magnitude)