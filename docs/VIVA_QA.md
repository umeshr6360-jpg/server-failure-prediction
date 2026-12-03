# Viva Questions and Answers

## Project / AI
1. **What is the aim of your project?** To predict server failures with machine learning, detect abnormal conditions and recover automatically using simulated actions.
2. **Which algorithm did you use and why?** Random Forest classifier. It is accurate, works well on small tables, handles non-linear patterns and gives feature importance.
3. **What is classification?** Predicting a category (Healthy/Warning/Critical) instead of a number.
4. **What are the input features and the output?** Inputs: CPU, RAM, disk, network, response time. Output: Healthy, Warning or Critical.
5. **What is a Random Forest?** Many decision trees trained on random parts of the data; their votes decide the final class.
6. **What is prediction confidence?** The model's probability for the chosen class (`predict_proba`).
7. **How did you train and test the model?** 80% of 1500 rows for training, 20% for testing, stratified split. Accuracy ≈ 98%.
8. **What is a confusion matrix?** A table of actual vs predicted classes that shows which mistakes are made.
9. **What is overfitting?** Model memorizes training data and fails on new data. We reduce it with `max_depth` and a separate test set.
10. **Is your dataset real?** It is generated with `generate_dataset.py` (sample data). A real project would collect logs from real servers.
11. **Difference between detection and prediction?** Detection uses fixed rules on current values; prediction uses an ML model learned from data.
12. **Why not only thresholds?** The ML model learns combinations (e.g. medium CPU + slow response) that single thresholds miss.
13. **How does self-healing choose an action?** A mapping: RAM → memory cleanup, disk → disk cleanup, CPU/slow response/network → service restart.
14. **Is it dangerous?** No. Actions only change numbers in a Python dictionary. No `os.system` or `subprocess` is used.
15. **How can it be improved?** Real server logs, time-series models (LSTM), email/SMS alerts, deployment on cloud.
16. **Why Streamlit?** Pure Python, fast to build interactive dashboards.
17. **What is `joblib` used for?** To save and load the trained model file.
18. **What does `psutil` do?** Reads real CPU, RAM, disk, network values of the machine.

## Git / GitHub
19. **What is Git?** A version-control system that tracks changes to files.
20. **What is GitHub?** A website that hosts Git repositories and adds collaboration features.
21. **What is GitHub Codespaces?** A cloud development environment (VS Code in the browser) created from a repository.
22. **What is a commit?** A saved snapshot of changes with a message.
23. **Difference between `git add`, `commit`, `push`?** add = stage changes; commit = save snapshot locally; push = upload commits to GitHub.
24. **What is a branch? Why use it?** An independent line of work so new features don't break `main`.
25. **What is a pull request?** A request to merge one branch into another, with review and discussion.
26. **What are GitHub Issues?** A tracker for bugs, tasks and ideas; can be closed by commits (`closes #1`).
27. **What is `.gitignore`?** A file listing files Git should ignore (e.g. `__pycache__`).
28. **What is a merge conflict?** Two branches changed the same lines; you must choose the final text manually.
29. **What is `requirements.txt`?** List of libraries so anyone can recreate the environment with `pip install -r`.
30. **What is `devcontainer.json`?** Configuration that makes Codespaces install dependencies and open ports automatically.
