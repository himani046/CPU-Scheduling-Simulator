import io

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from scheduler import ALGORITHMS, round_robin

st.set_page_config(page_title="CPU Scheduling Simulator", page_icon="⚙️", layout="wide")

st.title("⚙️ CPU Scheduling Simulator")
st.write(
    "Explore how operating systems schedule processes. Enter process details, "
    "choose an algorithm, and compare execution order and performance."
)

if "process_data" not in st.session_state:
    st.session_state.process_data = pd.DataFrame([
        {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
        {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 3},
        {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 2},
    ])

with st.sidebar:
    st.header("Simulation settings")
    algorithm = st.selectbox("Scheduling algorithm", [
        "FCFS", "SJF", "Priority", "Round Robin"
    ])
    quantum = 2
    if algorithm == "Round Robin":
        quantum = st.number_input("Time quantum", min_value=1, max_value=100, value=2, step=1)
    st.caption("Priority rule: a smaller priority number means a higher priority.")
    if st.button("Load sample processes", use_container_width=True):
        st.session_state.process_data = pd.DataFrame([
            {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
            {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
            {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 3},
            {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 2},
        ])

st.subheader("1. Process input")
st.caption("Edit the sample rows or add your own processes. All times must be non-negative integers; burst time must be positive.")
edited = st.data_editor(
    st.session_state.process_data,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    column_config={
        "pid": st.column_config.TextColumn("Process ID", required=True),
        "arrival_time": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, required=True),
        "burst_time": st.column_config.NumberColumn("Burst Time", min_value=1, step=1, required=True),
        "priority": st.column_config.NumberColumn("Priority (lower = higher)", step=1, required=True),
    },
    key="process_editor",
)
st.session_state.process_data = edited

run_col, _ = st.columns([1, 4])
with run_col:
    run_clicked = st.button("▶ Run simulation", type="primary", use_container_width=True)

if run_clicked:
    try:
        if edited.empty:
            raise ValueError("Add at least one process.")
        result = (
            round_robin(edited, int(quantum))
            if algorithm == "Round Robin"
            else ALGORITHMS[algorithm](edited)
        )
        st.session_state.last_result = result
        st.session_state.last_algorithm = algorithm
    except Exception as exc:
        st.error(str(exc))

if "last_result" in st.session_state:
    result = st.session_state.last_result
    st.subheader("2. Gantt chart")
    segments = result["segments"]
    fig, ax = plt.subplots(figsize=(12, 2.8))
    palette = plt.get_cmap("tab20")
    process_ids = list(dict.fromkeys(s["pid"] for s in segments if s["pid"] is not None))
    color_map = {pid: palette(i % 20) for i, pid in enumerate(process_ids)}
    for seg in segments:
        start, end, pid = seg["start"], seg["end"], seg["pid"]
        color = "#d9d9d9" if pid is None else color_map[pid]
        label = "Idle" if pid is None else pid
        ax.barh(0, end - start, left=start, height=0.55, color=color, edgecolor="black")
        ax.text((start + end) / 2, 0, label, ha="center", va="center", fontsize=9)
        ax.text(start, -0.43, str(start), ha="center", va="top", fontsize=8)
    if segments:
        ax.text(segments[-1]["end"], -0.43, str(segments[-1]["end"]), ha="center", va="top", fontsize=8)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title(f'{result["algorithm"]} — Gantt Chart')
    ax.set_xlim(left=min(s["start"] for s in segments), right=max(s["end"] for s in segments))
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    for spine in ("left", "right", "top"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.subheader("3. Process performance")
    summary = result["summary"]
    metric_cols = st.columns(5)
    metric_cols[0].metric("Avg Waiting Time", f'{summary["Average Waiting Time"]:.2f}')
    metric_cols[1].metric("Avg Turnaround Time", f'{summary["Average Turnaround Time"]:.2f}')
    metric_cols[2].metric("Avg Response Time", f'{summary["Average Response Time"]:.2f}')
    metric_cols[3].metric("CPU Utilization", f'{summary["CPU Utilization (%)"]:.1f}%')
    metric_cols[4].metric("Throughput", f'{summary["Throughput"]:.3f}')

    st.dataframe(result["table"], use_container_width=True, hide_index=True)
    csv = result["table"].to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download process results (CSV)", csv, "scheduling_results.csv", "text/csv")

    st.subheader("4. Compare all algorithms")
    if st.button("Compare algorithms using current processes"):
        try:
            comparisons = []
            for name, function in ALGORITHMS.items():
                item = function(edited)
                comparisons.append({"Algorithm": name, **item["summary"]})
            rr = round_robin(edited, int(quantum))
            comparisons.append({"Algorithm": "Round Robin", **rr["summary"]})
            comparison_df = pd.DataFrame(comparisons)
            st.session_state.comparison_df = comparison_df
        except Exception as exc:
            st.error(str(exc))
    if "comparison_df" in st.session_state:
        st.dataframe(st.session_state.comparison_df.round(3), use_container_width=True, hide_index=True)
        chart_data = st.session_state.comparison_df.set_index("Algorithm")[
            ["Average Waiting Time", "Average Turnaround Time", "Average Response Time"]
        ]
        st.bar_chart(chart_data)

st.divider()
st.caption("Operating Systems Mini Project • CPU Scheduling • Built with Python, Streamlit, Pandas and Matplotlib")
