"""
failure_prediction.py  (Module 2: AI Failure Prediction + Module 3: Failure Detection)
--------------------------------------------------------------------------------------
Part A - AI prediction : uses the trained Random Forest model to predict
                         Healthy / Warning / Critical with a confidence value.
Part B - Detection     : simple rules (thresholds) that find unusual CPU,
                         memory, disk, network and response-time values
                         and create alerts.
"""
import os
import joblib
import pandas as pd

from server_monitor import FEATURES

MODEL_PATH = os.path.join("models", "failure_model.pkl")

# ---- Thresholds used by the detection rules (percent, except response time) ----
THRESHOLDS = {
    "cpu_usage":        {"warning": 75, "critical": 90, "label": "CPU usage"},
    "ram_usage":        {"warning": 80, "critical": 92, "label": "Memory (RAM) usage"},
    "disk_usage":       {"warning": 85, "critical": 95, "label": "Disk usage"},
    "network_usage":    {"warning": 80, "critical": 95, "label": "Network usage"},
    "response_time_ms": {"warning": 400, "critical": 800, "label": "Response time"},
}


# ======================= Part A: AI prediction =======================
def load_model(path=MODEL_PATH):
    """Load the trained model. Returns None if the file does not exist."""
    if not os.path.exists(path):
        return None
    try:
        return joblib.load(path)
    except Exception as err:
        raise RuntimeError(f"Model file is damaged. Run train_model.py again. ({err})")


def predict_status(model, metrics):
    """
    Predict the server status.
    Returns: (label, confidence_percent, {class: probability_percent})
    """
    if model is None:
        raise RuntimeError("Model not found. Run: python train_model.py")
    row = pd.DataFrame([[metrics[f] for f in FEATURES]], columns=FEATURES)
    probabilities = model.predict_proba(row)[0]
    classes = list(model.classes_)
    best = probabilities.argmax()
    prob_dict = {c: round(float(p) * 100, 1) for c, p in zip(classes, probabilities)}
    return classes[best], round(float(probabilities[best]) * 100, 1), prob_dict


# ======================= Part B: Failure detection =======================
def detect_problems(metrics):
    """
    Check every metric against its thresholds.
    Returns a list of alerts. Each alert is a dictionary:
        {metric, severity ('warning'/'critical'), message}
    An empty list means everything is normal.
    """
    alerts = []
    for key, rule in THRESHOLDS.items():
        value = metrics[key]
        unit = " ms" if key == "response_time_ms" else "%"
        if value >= rule["critical"]:
            severity = "critical"
        elif value >= rule["warning"]:
            severity = "warning"
        else:
            continue
        alerts.append({
            "metric": key,
            "severity": severity,
            "message": f"{rule['label']} is {severity.upper()}: {value}{unit} "
                       f"(limit {rule[severity]}{unit})",
        })
    return alerts
