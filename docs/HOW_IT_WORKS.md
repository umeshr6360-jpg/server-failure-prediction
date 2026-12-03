# Working Principle & File Explanation

## Working principle (simple English)
1. **Monitor** – the system reads 5 numbers: CPU %, RAM %, disk %, network Mbps and response time.
2. **Predict** – a machine-learning model (Random Forest) was trained on 1500 past records. For a new reading it says *Healthy*, *Warning* or *Critical* and how sure it is (confidence %).
3. **Detect** – simple rules compare each number with a limit (e.g. CPU ≥ 90% is critical) and create alerts.
4. **Self-heal** – for each alert a suitable action is chosen: high RAM → memory cleanup, high disk → disk cleanup, high CPU / slow response → service restart. The action only changes numbers (simulation), then the AI predicts the status again.
5. **Show** – the dashboard displays everything and keeps a recovery history.

## Thresholds (warning / critical)
| Metric | Warning | Critical |
|---|---|---|
| CPU | 75% | 90% |
| RAM | 80% | 92% |
| Disk | 85% | 95% |
| Network | 80 Mbps | 95 Mbps |
| Response time | 400 ms | 800 ms |

## Explanation of each file
- **app.py** – the Streamlit web page: sidebar buttons, status banner, gauges, graphs, alerts, history, model info.
- **server_monitor.py** – gets real readings with `psutil` or makes simulated ones; can also inject a simulated failure.
- **failure_prediction.py** – loads the model, predicts status and confidence, and detects problems with thresholds.
- **self_healing.py** – chooses and simulates recovery actions, returns updated numbers and history records. Contains no dangerous commands.
- **train_model.py** – loads the CSV, splits 80/20, trains Random Forest, prints accuracy, saves `models/failure_model.pkl` and `models/metrics.json`.
- **generate_dataset.py** – creates `dataset/server_data.csv` with 1500 rows (fixed random seed).
- **requirements.txt** – Python libraries to install.
- **.devcontainer/devcontainer.json** – tells Codespaces to install libraries and open port 8501 automatically.

## Dataset columns
`cpu_usage, ram_usage, disk_usage, network_usage, response_time_ms, failure_label` (Healthy / Warning / Critical). Ranges of the classes overlap a little on purpose so the model accuracy is realistic.
