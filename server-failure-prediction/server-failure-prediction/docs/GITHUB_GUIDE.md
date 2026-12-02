# GitHub & Codespaces Guide (step by step)

## 1. Create a GitHub repository
1. Sign in at github.com → click **+ → New repository**.
2. Name: `server-failure-prediction`. Choose **Public**. Tick **Add a README file** and **.gitignore: Python**. Click **Create repository**.

## 2. Open it in GitHub Codespaces
1. On the repository page click the green **Code** button → **Codespaces** tab → **Create codespace on main**.
2. A VS Code editor opens **in your browser**. The bottom panel has a **Terminal**.

## 3. Create and organize project files
Easiest way: drag the unzipped project files into the Explorer panel on the left (or use right-click → Upload).
Or create them by terminal:
```bash
mkdir dataset models screenshots docs
touch app.py server_monitor.py failure_prediction.py self_healing.py train_model.py generate_dataset.py requirements.txt
```
Then paste code into each file. The final structure must match the README.

## 4. Install dependencies
```bash
pip install -r requirements.txt
```

## 5. Run the project
```bash
python generate_dataset.py   # creates dataset/server_data.csv (already included)
python train_model.py        # trains and saves the model
streamlit run app.py         # starts the dashboard on port 8501
```
Open the **PORTS** tab → port 8501 → click the globe icon. Stop the app with `Ctrl + C`.

## 6. Commit and push
```bash
git status
git add .
git commit -m "Add server failure prediction project"
git push origin main
```
(In Codespaces you are already logged in. You can also use the **Source Control** icon in the left bar.)

## 7. Create branches
```bash
git checkout -b feature/improve-dashboard
# ...edit files...
git add .
git commit -m "Improve dashboard colors"
git push -u origin feature/improve-dashboard
```
Useful: `git branch` (list), `git checkout main` (switch back).

## 8. Create a pull request
1. After pushing the branch, open the repository on GitHub. Click **Compare & pull request**.
2. Write a title ("Improve dashboard colors") and a description of what changed.
3. Click **Create pull request**. Review the *Files changed* tab, then **Merge pull request**.
4. Back in Codespaces: `git checkout main` then `git pull`.

## 9. Use GitHub Issues
1. Repository → **Issues** → **New issue**.
2. Suggested issues for this project:
   - "Add email alert simulation"
   - "Add network-based failure type"
   - "Improve model accuracy with more data"
3. Mention the issue in a commit: `git commit -m "Add email alert simulation, closes #1"`. Merging closes the issue automatically.

## 10. Explaining the project in a college demo
See `docs/SAMPLE_OUTPUT_AND_DEMO.md` for the 5-minute demo script.

## Tip: stop Codespaces to save free hours
Codespaces menu (bottom-left) → **Stop current codespace** when finished. Your files stay saved.

---
## Optional: working on your own Windows 11 PC with VS Code
```powershell
cd server-failure-prediction
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
streamlit run app.py
```
If PowerShell blocks activation, run: `Set-ExecutionPolicy -Scope Process Bypass` first. The browser opens at http://localhost:8501.
