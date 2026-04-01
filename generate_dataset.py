"""
Dataset Generation Script
"""

import os
import numpy as np
import pandas as pd

DATASET_SIZE = 5000
OUTPUT_PATH = "dataset/dataset.csv"


def generate_dataset():
    """Generate realistic infrastructure dataset."""
    print("Generating dataset...")
    
    np.random.seed(42)
    
    samples = []
    prev = None
    
    for i in range(DATASET_SIZE):
        if prev is None:
            servers = np.random.randint(2, 5)
            workload = np.random.uniform(40, 60)
        else:
            servers = prev['servers']
            if np.random.random() < 0.05:
                servers = max(1, min(4, servers + np.random.choice([-1, 1])))
            
            workload = prev['workload'] + np.random.normal(0, 3)
            workload = max(10, min(95, workload))
        
        cpu = workload + np.random.normal(0, 3)
        cpu = max(5, min(98, cpu))
        
        energy = (servers * 15) + (cpu * 0.8) + np.random.normal(0, 2)
        energy = max(10, energy)
        
        if prev:
            target_temp = 22 + (energy * 0.15)
            temperature = prev['temperature'] * 0.85 + target_temp * 0.15
        else:
            temperature = 25 + (energy * 0.1)
        temperature += np.random.normal(0, 0.5)
        temperature = max(20, min(55, temperature))
        
        # Efficiency formula
        efficiency = (workload / (servers * 100)) * 80
        efficiency += np.random.normal(0, 2)
        efficiency = max(20, min(92, efficiency))  # Cap at 92%
        
        sample = {
            'servers': int(servers),
            'workload': round(workload, 2),
            'cpu': round(cpu, 2),
            'energy': round(energy, 2),
            'temperature': round(temperature, 2),
            'efficiency': round(efficiency, 2)
        }
        
        samples.append(sample)
        prev = sample
        
        if (i + 1) % 1000 == 0:
            print(f"  Generated {i + 1}/{DATASET_SIZE}")
    
    df = pd.DataFrame(samples)
    
    # Create directory and save
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    
    print(f"\n✅ Dataset saved to {OUTPUT_PATH}")
    print(f"   Samples: {len(df)}")
    print(f"   Efficiency range: {df['efficiency'].min():.2f} - {df['efficiency'].max():.2f}")


if __name__ == "__main__":
    generate_dataset()