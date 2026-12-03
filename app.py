"""
app.py  (Module 5: Streamlit Dashboard)
---------------------------------------
Run:  streamlit run app.py
"""
import json
import os
import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import server_monitor as monitor
import failure_prediction as fp
import self_healing as healer

st.set_page_config(page_title="AI Server Failure Prediction", page_icon="🖥️", layout="wide")

STATUS_COLORS = {"Healthy": "#16a34a", "Warning": "#f59e0b", "Critical": "#dc2626"}
STATUS_ICONS = {"Healthy": "✅", "Warning": "⚠️", "Critical": "🚨"}
MAX_POINTS = 60          # how many readings the graphs remember


# ---------------------------------------------------------------- model
@st.cache_resource
def get_model():
    """Load the model; train it automatically if it does not exist yet."""
    try:
        model = fp.load_model()
    except RuntimeError:          # e.g. saved with another scikit-learn version
        model = None
    if model is None:
        import train_model
        model = train_model.train()
    return model


def predict(metrics):
    return fp.predict_status(get_model(), metrics)


# ---------------------------------------------------------------- state
def init_state():
    if "metrics" not in st.session_state:
        first = monitor.generate_sample_metrics("healthy")
        st.session_state.metrics = first
        st.session_state.history = [{"Time": monitor.timestamp(), **first}]
        st.session_state.recovery_log = []
        st.session_state.event_log = ["Dashboard started"]


def add_reading(metrics):
    st.session_state.metrics = metrics
    st.session_state.history.append({"Time": monitor.timestamp(), **metrics})
    st.session_state.history = st.session_state.history[-MAX_POINTS:]


def log(text):
    st.session_state.event_log.insert(0, f"{monitor.timestamp()}  {text}")
    st.session_state.event_log = st.session_state.event_log[:15]


def run_recovery(manual=True):
    """Detect problems -> choose actions -> simulate them -> update status."""
    metrics = st.session_state.metrics
    alerts = fp.detect_problems(metrics)
    status_before, _, _ = predict(metrics)
    new_metrics, records = healer.heal(metrics, alerts, status_before, predict)
    if not records:
        st.toast("Server is already healthy - nothing to recover.", icon="✅")
        return
    add_reading(new_metrics)
    st.session_state.recovery_log.extend(records)
    names = ", ".join(r["Action"] for r in records)
    log(("Manual" if manual else "Auto") + f" recovery: {names}")
    st.toast("Recovery completed (simulated).", icon="🛠️")


# ---------------------------------------------------------------- charts
def gauge(title, value, warn, crit):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, title={"text": title}, number={"suffix": "%"},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#2563eb"},
               "steps": [{"range": [0, warn], "color": "#dcfce7"},
                         {"range": [warn, crit], "color": "#fef3c7"},
                         {"range": [crit, 100], "color": "#fee2e2"}]}))
    fig.update_layout(height=230, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def usage_chart(df):
    long_df = df.melt(id_vars="Time",
                      value_vars=["cpu_usage", "ram_usage", "disk_usage", "network_usage"],
                      var_name="Metric", value_name="Percent")
    fig = px.line(long_df, x="Time", y="Percent", color="Metric", markers=True,
                  title="Server performance over time")
    fig.update_layout(height=340, yaxis_range=[0, 105], margin=dict(t=50, b=10))
    return fig


def response_chart(df):
    fig = px.area(df, x="Time", y="response_time_ms", title="Response time (ms)")
    fig.update_layout(height=260, margin=dict(t=50, b=10))
    return fig


def probability_chart(probs):
    order = ["Healthy", "Warning", "Critical"]
    fig = go.Figure(go.Bar(x=order, y=[probs.get(o, 0) for o in order],
                           marker_color=[STATUS_COLORS[o] for o in order],
                           text=[f"{probs.get(o, 0)}%" for o in order], textposition="auto"))
    fig.update_layout(height=260, title="AI prediction probabilities", yaxis_range=[0, 100],
                      margin=dict(t=50, b=10))
    return fig


# ---------------------------------------------------------------- page
init_state()

# ---- sidebar controls
st.sidebar.title("🎛️ Controls")
source = st.sidebar.radio("Data source", ["Simulated server", "Real (this machine)"])
failure_type = st.sidebar.selectbox("Failure type to simulate", monitor.FAILURE_TYPES)
auto_heal = st.sidebar.checkbox("Enable automatic self-healing", value=False)
auto_refresh = st.sidebar.checkbox("Auto-refresh every 3 seconds", value=False)

if st.sidebar.button("🔄 Get new reading"):
    try:
        if source == "Real (this machine)":
            add_reading(monitor.get_real_metrics())
        else:
            add_reading(monitor.next_healthy_reading(st.session_state.metrics))
    except RuntimeError as err:
        st.sidebar.error(str(err))

if st.sidebar.button("💥 Simulate server failure"):
    add_reading(monitor.simulate_failure(st.session_state.metrics, failure_type))
    log(f"Failure injected: {failure_type}")

if st.sidebar.button("🛠️ Simulate recovery"):
    run_recovery(manual=True)

if st.sidebar.button("♻️ Reset dashboard"):
    for key in ["metrics", "history", "recovery_log", "event_log"]:
        st.session_state.pop(key, None)
    st.rerun()

# ---- current prediction
metrics = st.session_state.metrics
try:
    status, confidence, probs = predict(metrics)
except Exception as err:
    st.error(f"Prediction error: {err}")
    st.stop()
alerts = fp.detect_problems(metrics)

# automatic healing (only when a problem exists)
if auto_heal and alerts:
    run_recovery(manual=False)
    metrics = st.session_state.metrics
    status, confidence, probs = predict(metrics)
    alerts = fp.detect_problems(metrics)

# ---- header
st.title("🖥️ AI-Powered Server Failure Prediction and Self-Healing System")
st.caption("Monitor → Predict → Detect → Self-heal   |   all recovery actions are simulated and safe")

color = STATUS_COLORS[status]
st.markdown(
    f"<div style='background:{color};color:white;padding:18px;border-radius:12px;"
    f"font-size:26px;font-weight:700;text-align:center'>"
    f"{STATUS_ICONS[status]} Server status: {status.upper()} &nbsp;|&nbsp; AI confidence: {confidence}%</div>",
    unsafe_allow_html=True)
st.write("")

tab_dash, tab_history, tab_model = st.tabs(["📊 Dashboard", "📜 Recovery history", "🤖 Model info"])

with tab_dash:
    history_df = pd.DataFrame(st.session_state.history)
    prev = history_df.iloc[-2] if len(history_df) > 1 else history_df.iloc[-1]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("CPU", f"{metrics['cpu_usage']}%", f"{metrics['cpu_usage'] - prev['cpu_usage']:.1f}", delta_color="inverse")
    c2.metric("RAM", f"{metrics['ram_usage']}%", f"{metrics['ram_usage'] - prev['ram_usage']:.1f}", delta_color="inverse")
    c3.metric("Disk", f"{metrics['disk_usage']}%", f"{metrics['disk_usage'] - prev['disk_usage']:.1f}", delta_color="inverse")
    c4.metric("Network", f"{metrics['network_usage']} Mbps", f"{metrics['network_usage'] - prev['network_usage']:.1f}", delta_color="off")
    c5.metric("Response", f"{metrics['response_time_ms']:.0f} ms", f"{metrics['response_time_ms'] - prev['response_time_ms']:.0f}", delta_color="inverse")

    g1, g2, g3 = st.columns(3)
    g1.plotly_chart(gauge("CPU usage", metrics["cpu_usage"], 75, 90))
    g2.plotly_chart(gauge("RAM usage", metrics["ram_usage"], 80, 92))
    g3.plotly_chart(gauge("Disk usage", metrics["disk_usage"], 85, 95))

    left, right = st.columns([2, 1])
    with left:
        st.plotly_chart(usage_chart(history_df))
    with right:
        st.plotly_chart(probability_chart(probs))

    a_col, r_col = st.columns(2)
    with a_col:
        st.subheader("🔔 Warning notifications")
        if not alerts:
            st.success("No alerts. All metrics are normal.")
        for a in alerts:
            (st.error if a["severity"] == "critical" else st.warning)(a["message"])
    with r_col:
        st.subheader("🛠️ Recommended recovery actions")
        actions = healer.choose_actions(alerts)
        if not actions:
            st.info("No recovery action needed.")
        for act in actions:
            st.info(act)
        st.caption("Recent events")
        for line in st.session_state.event_log[:5]:
            st.text(line)

    st.plotly_chart(response_chart(history_df))

with tab_history:
    st.subheader("Recovery history")
    if st.session_state.recovery_log:
        st.dataframe(pd.DataFrame(st.session_state.recovery_log))
        csv = pd.DataFrame(st.session_state.recovery_log).to_csv(index=False)
        st.download_button("⬇️ Download history (CSV)", csv, "recovery_history.csv", "text/csv")
    else:
        st.info("No recovery has happened yet. Click '💥 Simulate server failure' and then '🛠️ Simulate recovery'.")
    st.subheader("Raw readings")
    st.dataframe(pd.DataFrame(st.session_state.history))

with tab_model:
    st.subheader("Machine learning model")
    st.write("Algorithm: **Random Forest Classifier** (scikit-learn). Input: CPU, RAM, disk, network, "
             "response time. Output: Healthy / Warning / Critical.")
    metrics_file = os.path.join("models", "metrics.json")
    if os.path.exists(metrics_file):
        with open(metrics_file) as f:
            info = json.load(f)
        m1, m2, m3 = st.columns(3)
        m1.metric("Test accuracy", f"{info['accuracy']}%")
        m2.metric("Training rows", info["train_rows"])
        m3.metric("Testing rows", info["test_rows"])
        imp = pd.DataFrame({"Feature": list(info["feature_importance"].keys()),
                            "Importance": list(info["feature_importance"].values())})
        st.plotly_chart(px.bar(imp, x="Feature", y="Importance", title="Which feature matters most?"))
        cm = pd.DataFrame(info["confusion_matrix"], index=info["labels"], columns=info["labels"])
        st.plotly_chart(px.imshow(cm, text_auto=True, title="Confusion matrix (rows = actual, columns = predicted)",
                                  labels=dict(x="Predicted", y="Actual")))
    else:
        st.warning("Run `python train_model.py` to see model results.")

# ---- auto refresh (keep at the very end of the script)
if auto_refresh:
    time.sleep(3)
    try:
        if source == "Real (this machine)":
            add_reading(monitor.get_real_metrics())
        else:
            add_reading(monitor.next_healthy_reading(st.session_state.metrics))
    except RuntimeError:
        pass
    st.rerun()
