# 🖥️ AI-Powered Server Failure Prediction and Self-Healing System

A beginner-friendly college mini-project (Git & GitHub subject). The system **monitors** a server, **predicts** failures with machine learning, **detects** abnormal conditions and **self-heals** using safe, simulated recovery actions. Everything is shown on a Streamlit dashboard.

> ✅ Runs fully in **GitHub Codespaces** (browser only). No database, no external API, no local install needed.

## Features
| Module | File | What it does |
|---|---|---|
| 1. Server Monitoring | `server_monitor.py` | Collects CPU, RAM, disk, network, response time (real via `psutil` or simulated) |
| 2. AI Failure Prediction | `failure_prediction.py`, `train_model.py` | Random Forest predicts **Healthy / Warning / Critical** with confidence % |
| 3. Failure Detection | `failure_prediction.py` | Threshold rules raise alerts for CPU, memory, disk, network, response time |
| 4. Self-Healing | `self_healing.py` | Picks and *simulates* memory cleanup, service restart, disk cleanup; keeps history |
| 5. Dashboard | `app.py` | Gauges, live graphs, alerts, failure/recovery buttons, history, model info |

## Project structure
```
server-failure-prediction/
├── app.py                 # Streamlit dashboard
├── server_monitor.py      # Module 1
├── failure_prediction.py  # Modules 2 + 3
├── self_healing.py        # Module 4
├── train_model.py         # trains the ML model
├── generate_dataset.py    # (re)creates the dataset
├── requirements.txt
├── dataset/server_data.csv   # 1500 sample records
├── models/failure_model.pkl  # trained model (+ metrics.json)
├── screenshots/           # put your demo screenshots here
├── docs/                  # guides, architecture, viva Q&A
└── .devcontainer/devcontainer.json  # auto-setup for Codespaces
```

## Quick start (GitHub Codespaces)
1. Create a new GitHub repository and upload / push these files (see `docs/GITHUB_GUIDE.md`).
2. Click **Code → Codespaces → Create codespace on main**. Wait for setup (dependencies install automatically).
3. In the Codespaces terminal run:
   ```bash
   pip install -r requirements.txt     # only if not already installed
   python train_model.py               # optional: retrain the model
   streamlit run app.py
   ```
4. A popup says *"Your application is running on port 8501"* → click **Open in Browser**. (If it is missing: **PORTS** tab → port 8501 → globe icon.)

## How to use the dashboard
1. Watch the status banner (green = Healthy).
2. Click **🔄 Get new reading** to see live-looking values.
3. Choose a failure type and click **💥 Simulate server failure** → status turns Critical, alerts appear.
4. Click **🛠️ Simulate recovery** → actions run, status returns to Healthy, history is saved.
5. Tick **automatic self-healing** to let the system recover by itself.

## Architecture
See `docs/ARCHITECTURE.md` (diagram), `docs/HOW_IT_WORKS.md`, `docs/SAMPLE_OUTPUT_AND_DEMO.md` and `docs/VIVA_QA.md`.

## Safety
All recovery actions only change numbers in memory. The code never runs system commands, restarts real services or deletes files.

## Tech stack
Python • scikit-learn • Pandas • NumPy • Streamlit • Plotly • Git & GitHub • Codespaces
