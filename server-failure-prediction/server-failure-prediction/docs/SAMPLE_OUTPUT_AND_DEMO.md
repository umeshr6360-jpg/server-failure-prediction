# Sample Output & Demonstration Procedure

## Sample output of `python train_model.py`
```
Training rows: 1200   Testing rows: 300
Accuracy: 98.33%

              precision    recall  f1-score   support
     Healthy       0.99      0.99      0.99       152
     Warning       0.96      0.99      0.97        87
    Critical       1.00      0.95      0.97        61

Confusion matrix (rows = actual, columns = predicted):
          Healthy  Warning  Critical
Healthy       151        1         0
Warning         1       86         0
Critical        0        3        58

Model saved to models/failure_model.pkl
```
(Your numbers may differ slightly if you regenerate the dataset.)

## Sample dashboard behaviour
| Step | CPU | RAM | Disk | Status shown | Alerts |
|---|---|---|---|---|---|
| Normal | 34% | 48% | 55% | ✅ Healthy (99%) | none |
| After "Simulate failure → Memory overload" | 34% | 96% | 55% | 🚨 Critical (98%) | RAM CRITICAL, response time |
| After "Simulate recovery" | 22% | 47% | 55% | ✅ Healthy (99%) | none |

Sample recovery-history row:
`Time 10:42:15 | Problem RAM | Action Memory cleanup (simulated) | Before Critical → After Healthy | RAM 96.3 -> 49.0`

## 5-minute demo script
1. **Intro (30 s)** – "This system monitors a server, predicts failures with AI and heals itself safely."
2. **Show GitHub (60 s)** – repository, folder structure, commits, a branch, a merged pull request and an issue.
3. **Show Codespaces (30 s)** – "Everything runs in the browser; I ran `streamlit run app.py`."
4. **Normal state (45 s)** – point to green banner, gauges, graphs, confidence.
5. **Inject failure (60 s)** – choose *Memory overload*, click **Simulate server failure** → Critical, alerts, recommended action.
6. **Recovery (60 s)** – click **Simulate recovery** → Healthy, open *Recovery history* tab.
7. **Model tab (30 s)** – accuracy, feature importance, confusion matrix.
8. **Close (15 s)** – safety: actions are simulated; future work: real alerts, LSTM, cloud deployment.

Take screenshots of steps 4–6 and save them in the `screenshots/` folder, then commit them.
