"""
Model Training Script
"""

import os
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error


def train_model():
    """Train the efficiency prediction model."""
    print("Loading dataset...")
    
    if not os.path.exists("dataset/dataset.csv"):
        print("❌ Dataset not found! Run generate_dataset.py first.")
        return
    
    df = pd.read_csv("dataset/dataset.csv")
    print(f"   Loaded {len(df)} samples")
    
    # Prepare data
    X = df[['servers', 'workload', 'cpu', 'energy', 'temperature']].values
    y = df['efficiency'].values
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"   Train: {len(X_train)}, Test: {len(X_test)}")
    
    # Scale
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train
    print("\nTraining model...")
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_scaled)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"\n📊 Results:")
    print(f"   R² Score: {r2:.4f}")
    print(f"   MAE: {mae:.4f}")
    
    # Save
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, "models/efficiency_model.pkl")
    joblib.dump(scaler, "models/scaler.pkl")
    
    print(f"\n✅ Model saved to models/efficiency_model.pkl")
    print(f"✅ Scaler saved to models/scaler.pkl")


if __name__ == "__main__":
    train_model()