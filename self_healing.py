"""
self_healing.py  (Module 4: Self-Healing Mechanism)
---------------------------------------------------
Chooses a recovery action for each alert and SIMULATES it.

SAFETY: this file only changes numbers inside a Python dictionary.
It never runs system commands, never restarts real services and never
deletes real files. (No os.system, no subprocess.)
"""
import random

from server_monitor import timestamp

# Which simulated action fixes which problem
ACTION_FOR_METRIC = {
    "cpu_usage": "Restart service (simulated)",
    "ram_usage": "Memory cleanup (simulated)",
    "disk_usage": "Disk cleanup (simulated)",
    "network_usage": "Restart service (simulated)",
    "response_time_ms": "Restart service (simulated)",
}


def choose_actions(alerts):
    """Return the unique list of actions needed for the given alerts."""
    actions = []
    for alert in alerts:
        action = ACTION_FOR_METRIC.get(alert["metric"])
        if action and action not in actions:
            actions.append(action)
    return actions


def _clip(value, low=0.0):
    return round(max(low, value), 1)


def apply_action(metrics, action):
    """Pretend to run one recovery action and return the NEW metrics."""
    m = dict(metrics)
    if action == "Memory cleanup (simulated)":
        m["ram_usage"] = _clip(m["ram_usage"] - random.uniform(35, 50), 25)
        m["cpu_usage"] = _clip(m["cpu_usage"] - random.uniform(5, 15), 10)
    elif action == "Disk cleanup (simulated)":
        m["disk_usage"] = _clip(m["disk_usage"] - random.uniform(25, 40), 30)
    elif action == "Restart service (simulated)":
        m["cpu_usage"] = _clip(random.uniform(20, 45))
        m["ram_usage"] = _clip(m["ram_usage"] - random.uniform(10, 20), 25)
        m["network_usage"] = _clip(random.uniform(10, 45))
    # response time improves after every action
    stress = max(m["cpu_usage"], m["ram_usage"]) / 100
    m["response_time_ms"] = round(80 + 900 * stress ** 3 + random.uniform(-15, 15), 0)
    return m


def heal(metrics, alerts, status_before, predict_fn):
    """
    Run the full self-healing cycle.

    metrics       : current readings
    alerts        : alerts from failure_prediction.detect_problems()
    status_before : status predicted before healing
    predict_fn    : function(metrics) -> (status, confidence, probabilities)

    Returns: (new_metrics, history_records)
    """
    actions = choose_actions(alerts)
    if not actions:
        return metrics, []

    new_metrics = dict(metrics)
    records = []
    for action in actions:
        before = dict(new_metrics)
        new_metrics = apply_action(new_metrics, action)
        status_after, _, _ = predict_fn(new_metrics)
        issues = ", ".join(
            a["metric"].replace("_usage", "").replace("_ms", "").upper()
            for a in alerts if ACTION_FOR_METRIC.get(a["metric"]) == action
        )
        records.append({
            "Time": timestamp(),
            "Problem": issues,
            "Action": action,
            "Status Before": status_before,
            "Status After": status_after,
            "CPU %": f"{before['cpu_usage']} -> {new_metrics['cpu_usage']}",
            "RAM %": f"{before['ram_usage']} -> {new_metrics['ram_usage']}",
            "Disk %": f"{before['disk_usage']} -> {new_metrics['disk_usage']}",
        })
        status_before = status_after
    return new_metrics, records
