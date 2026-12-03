# Architecture

```mermaid
flowchart LR
    A[Server / Simulated data<br/>server_monitor.py] --> B[Metrics: CPU, RAM, Disk,<br/>Network, Response time]
    D[(dataset/server_data.csv)] --> E[train_model.py<br/>Random Forest]
    E --> F[(models/failure_model.pkl)]
    B --> G[AI Prediction<br/>failure_prediction.py]
    F --> G
    B --> H[Failure Detection<br/>threshold alerts]
    G --> I[Status + Confidence]
    H --> J[Alerts]
    J --> K[Self-Healing<br/>self_healing.py<br/>simulated actions]
    K --> B
    K --> L[Recovery history]
    I --> M[Streamlit Dashboard<br/>app.py]
    J --> M
    L --> M
    B --> M
```

## Same diagram in plain text
```
 +------------------+      +---------------------+
 | server_monitor   | ---> | Metrics (5 values)  |
 +------------------+      +----------+----------+
                                      |
        +-----------------------------+---------------------------+
        v                                                         v
 +--------------+   uses   +------------------+          +----------------+
 | AI Prediction| <------- | failure_model.pkl|          | Failure        |
 | (Random      |          | (from train_model|          | Detection      |
 |  Forest)     |          |  + dataset CSV)  |          | (thresholds)   |
 +------+-------+          +------------------+          +--------+-------+
        | Healthy/Warning/Critical + confidence                   | alerts
        |                                                         v
        |                                              +--------------------+
        |                                              | Self-Healing       |
        |                                              | (simulated actions)|--> back to Metrics
        |                                              +---------+----------+
        v                                                        v
 +--------------------------------------------------------------------+
 |                  Streamlit Dashboard (app.py)                      |
 +--------------------------------------------------------------------+
```
