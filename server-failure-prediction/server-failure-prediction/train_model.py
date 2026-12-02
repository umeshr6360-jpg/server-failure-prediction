"""
train_model.py  (Machine Learning training)
-------------------------------------------
Trains a Random Forest classifier on dataset/server_data.csv
and saves it to models/failure_model.pkl.

Run:  python train_model.py
"""
import json
import os
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from server_monitor import FEATURES

DATA_FILE = os.path.join("dataset", "server_data.csv")
MODEL_FILE = os.path.join("models", "failure_model.pkl")
METRICS_FILE = os.path.join("models", "metrics.json")
TARGET = "failure_label"


def train():
    # 1. Load data
    if not os.path.exists(DATA_FILE):
        print(f"{DATA_FILE} not found - creating it with generate_dataset.py ...")
        import generate_dataset
        generate_dataset.main()
    try:
        df = pd.read_csv(DATA_FILE)
    except Exception as err:
        print("Could not read dataset:", err)
        sys.exit(1)

    missing = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing:
        print("Dataset is missing columns:", missing)
        sys.exit(1)
    df = df.dropna()

    # 2. Split into training (80%) and testing (20%) data
    X = df[FEATURES]
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 3. Train the model
    model = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42)
    model.fit(X_train, y_train)

    # 4. Test the model
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    labels = ["Healthy", "Warning", "Critical"]
    report = classification_report(y_test, predictions, labels=labels, output_dict=True, zero_division=0)
    matrix = confusion_matrix(y_test, predictions, labels=labels)

    print(f"Training rows: {len(X_train)}   Testing rows: {len(X_test)}")
    print(f"Accuracy: {accuracy * 100:.2f}%\n")
    print(classification_report(y_test, predictions, labels=labels, zero_division=0))
    print("Confusion matrix (rows = actual, columns = predicted):")
    print(pd.DataFrame(matrix, index=labels, columns=labels))

    # 5. Save the model and the results
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_FILE)
    results = {
        "accuracy": round(accuracy * 100, 2),
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "labels": labels,
        "confusion_matrix": matrix.tolist(),
        "feature_importance": {f: round(float(i), 4) for f, i in zip(FEATURES, model.feature_importances_)},
        "per_class_f1": {l: round(report[l]["f1-score"], 3) for l in labels},
    }
    with open(METRICS_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nModel saved to {MODEL_FILE}")
    return model


if __name__ == "__main__":
    train()
