#!/usr/bin/env python3

"""
train_model.py
Industrial AI predictive maintenance trainer
"""

import os
import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# ==========================================
# PATHS
# ==========================================

DATASET = os.path.expanduser(
    "~/cleaning_robot_ws/ai_data/robot_dataset.csv"
)

MODEL_DIR = os.path.expanduser(
    "~/cleaning_robot_ws/src/robot_ai/models"
)

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "anomaly_model.pkl"
)

# ==========================================
# LOAD DATASET
# ==========================================

print("\nLoading dataset...")

df = pd.read_csv(DATASET)

print(df.head())

# ==========================================
# KEEP ONLY NUMERIC COLUMNS
# ==========================================

features = [
    "x",
    "y",
    "battery",
    "distance",
    "coverage_pct",
    "speed",
    "human_nearby",
    "spray_active",
    "liquid_level"
]

features = [f for f in features if f in df.columns]

for col in df.columns:
    if df[col].dtype != object:
        features.append(col)

print("\nFeatures used:")
print(features)

X = df[features].fillna(0)

# ==========================================
# NORMALIZATION
# ==========================================

print("\nScaling data...")

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)

# ==========================================
# TRAIN ISOLATION FOREST
# ==========================================

print("\nTraining AI model...")

model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

model.fit(X_scaled)

# ==========================================
# SAVE MODEL
# ==========================================

os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump({
    "model": model,
    "scaler": scaler,
    "features": features
}, MODEL_PATH)

print("\nAI model saved successfully")
print(MODEL_PATH)
