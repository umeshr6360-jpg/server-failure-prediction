"""
generate_dataset.py
-------------------
Creates the sample dataset  dataset/server_data.csv  (1500 rows).

Each row is ONE reading of a server:
    cpu_usage, ram_usage, disk_usage   -> percentage (0-100)
    network_usage                      -> Mbps on a 100 Mbps link (0-100)
    response_time_ms                   -> how slow the server answers
    failure_label                      -> Healthy / Warning / Critical

Run:  python generate_dataset.py
"""
import os
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)       # fixed seed -> same data every time
N_ROWS = 1500
OUT_FILE = os.path.join("dataset", "server_data.csv")

# (low, high) range of each metric for each level of "stress"
# The ranges overlap a little on purpose, like real servers (so accuracy is
# realistic and not a perfect 100%).
NORMAL = {"cpu": (10, 70), "ram": (20, 72), "disk": (20, 82), "net": (5, 60)}
WARN = {"cpu": (68, 92), "ram": (72, 94), "disk": (78, 96), "net": (55, 90)}
CRIT = {"cpu": (86, 100), "ram": (88, 100), "disk": (92, 100), "net": (80, 100)}


def pick(level_range, metric):
    low, high = level_range[metric]
    return RNG.uniform(low, high)


def make_row(label):
    metrics = ["cpu", "ram", "disk", "net"]
    levels = {m: NORMAL for m in metrics}

    if label == "Warning":
        # 1 or 2 metrics are in the "warning" zone
        for m in RNG.choice(["cpu", "ram", "disk"], size=RNG.integers(1, 3), replace=False):
            levels[m] = WARN
    elif label == "Critical":
        # 1 to 3 metrics are in the "critical" zone, the rest may be warning/normal
        chosen = RNG.choice(["cpu", "ram", "disk"], size=RNG.integers(1, 4), replace=False)
        for m in chosen:
            levels[m] = CRIT
        for m in metrics:
            if m not in chosen and RNG.random() < 0.4:
                levels[m] = WARN

    cpu = pick(levels["cpu"], "cpu")
    ram = pick(levels["ram"], "ram")
    disk = pick(levels["disk"], "disk")
    net = pick(levels["net"], "net")

    # response time grows when the server is stressed
    stress = max(cpu, ram) / 100
    response = 80 + 900 * stress ** 3 + RNG.normal(0, 30)
    if label == "Critical":
        response += RNG.uniform(200, 700)
    elif label == "Warning":
        response += RNG.uniform(50, 250)
    response = max(response, 30)

    return {
        "cpu_usage": round(cpu, 1),
        "ram_usage": round(ram, 1),
        "disk_usage": round(disk, 1),
        "network_usage": round(net, 1),
        "response_time_ms": round(response, 0),
        "failure_label": label,
    }


def main():
    labels = RNG.choice(["Healthy", "Warning", "Critical"], size=N_ROWS, p=[0.5, 0.3, 0.2])
    df = pd.DataFrame([make_row(lab) for lab in labels])
    os.makedirs("dataset", exist_ok=True)
    df.to_csv(OUT_FILE, index=False)
    print(f"Saved {len(df)} rows to {OUT_FILE}")
    print(df["failure_label"].value_counts())


if __name__ == "__main__":
    main()
