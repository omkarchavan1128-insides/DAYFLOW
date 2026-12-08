
from pathlib import Path

import numpy as np
import joblib

from sklearn.ensemble import RandomForestRegressor

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "productivity_model.pkl"

# Reproducible sample training dataset
rng = np.random.default_rng(42)

samples = 1500

# Features:
# priority: 1=Low, 2=Medium, 3=High, 4=Critical
# description_length: number of words
# deadline_days: days remaining
# complexity: estimated complexity from 1 to 10

priority = rng.integers(1, 5, samples)
description_length = rng.integers(5, 300, samples)
deadline_days = rng.integers(0, 30, samples)
complexity = rng.integers(1, 11, samples)

X = np.column_stack([
    priority,
    description_length,
    deadline_days,
    complexity
])

# Synthetic estimated hours
noise = rng.normal(0, 0.8, samples)

y = (
    0.5
    + complexity * 0.65
    + description_length * 0.008
    + priority * 0.3
    - deadline_days * 0.015
    + noise
)

y = np.maximum(y, 0.5)

model = RandomForestRegressor(
    n_estimators=150,
    max_depth=12,
    random_state=42,
    n_jobs=-1
)

model.fit(X, y)

joblib.dump(model, MODEL_PATH)

print("DAYFLOW ML model trained successfully.")
print("Model saved at:", MODEL_PATH)
