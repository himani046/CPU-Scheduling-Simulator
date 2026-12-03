import io
import random

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from scheduler import ALGORITHMS, round_robin

st.set_page_config(page_title="CPU Scheduling Lab", page_icon="⚡", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family: 'DM Sans', sans-serif;}
.stApp {background: linear-gradient(135deg,#f5f7ff 0%,#eef6ff 48%,#f8f2ff 100%);}
.block-container {padding-top: 1.8rem; max-width: 1450px;}
.hero {padding: 1.65rem 2rem; border-radius: 22px; color: white;
background: linear-gradient(110deg,#4338ca 0%,#6d28d9 48%,#db2777 100%);
box-shadow: 0 12px 32px rgba(79,70,229,.20); margin-bottom: 1.2rem;}
.hero h1 {color:white; font-size:2.35rem; font-weight:800; margin:0;}
.hero p {color:#ede9fe; font-size:1rem; margin:.45rem 0 0 0;}
div[data-testid="stMetric"] {background: white; border:1px solid #e5e7eb;
padding: 15px 17px; border-radius:16px; box-shadow:0 4px 14px rgba(30,41,59,.05);}
div[data-testid="stMetricLabel"] {color:#64748b;}
div[data-testid="stMetricValue"] {color:#312e81;}
div.stButton > button[kind="primary"] {background:linear-gradient(90deg,#4f46e5,#9333ea); border:0;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#eef2ff,#fdf2f8);}
h2, h3 {color:#312e81;}
div[data-testid="stTabs"] button {font-weight:700;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>⚡ CPU Scheduling Lab</h1>
  <p>Visualize operating-system scheduling, explore process execution, and compare algorithm performance.</p>
</div>
""", unsafe_allow_html=True)

SAMPLE = [
    {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
    {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
    {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 3},
    {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 2},
]
if "process_data" not in st.session_state:
    st.session_state.process_data = pd.DataFrame(SAMPLE)

with st.sidebar:
    st.markdown("## 🎛️ Simulation controls")
    algorithm = st.selectbox("Choose algorithm", [
        "FCFS", "SJF (Non-preemptive)", "SRTF (Preemptive SJF)",
        "Priority (Non-preemptive)", "Priority (Preemptive)", "Round Robin"
    ])
    quantum = st.number_input("Round Robin time quantum", 1, 50, 2) if algorithm == "Round Robin" else 2
    st.caption("Priority convention: smaller number = higher priority.")
    st.divider()
    st.markdown("### 🎲 Quick process generator")
    count = st.slider("Number of processes", 3, 10, 5)
    max_arrival = st.slider("Maximum arrival time", 0, 15, 5)
    max_burst = st.slider("Maximum burst time", 2, 20, 10)
    if st.button("Generate random processes", use_container_width=True):
        random.seed()
        st.session_state.process_data = pd.DataFrame([
            {"pid": f"P{i+1}", "arrival_time": random.randint(0, max_arrival),
             "burst_time": random.randint(1, max_burst), "priority": random.randint(1, 5)}
            for i in range(count)
        ])
        st.session_state.pop("last_result", None)
        st.session_state.pop("comparison_df", None)
    if st.button("Restore sample data", use_container_width=True):
        st.session_state.process_data = pd.DataFrame(SAMPLE)
        st.session_state.pop("last_result", None)
        st.session_state.pop("comparison_df", None)

st.markdown("### 🧩 Process configuration")
st.write("Add, remove, or edit processes. Arrival and burst times are measured in time units.")
edited = st.data_editor(
    st.session_state.process_data, num_rows="dynamic", use_container_width=True,
    hide_index=True, key="process_editor",
    column_config={
        "pid": st.column_config.TextColumn("Process ID", required=True),
        "arrival_time": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, required=True),
        "burst_time": st.column_config.NumberColumn("Burst Time", min_value=1, step=1, required=True),
        "priority": st.column_config.NumberColumn("Priority · 1 is highest", step=1, required=True),
    },
)
st.session_state.process_data = edited

left, right = st.columns([1, 4])
with left:
    run_clicked = st.button("▶ Run simulation", type="primary", use_container_width=True)
with right:
    st.caption("Tip: Try changing arrival times, burst times, and priorities to see how the schedule changes.")

if run_clicked:
    try:
        if edited.empty:
            raise ValueError("Add at least one process.")
        result = round_robin(edited, int(quantum)) if algorithm == "Round Robin" else ALGORITHMS[algorithm](edited)
        st.session_state.last_result = result
        st.session_state.last_algorithm = algorithm
        st.session_state.pop("comparison_df", None)
    except Exception as exc:
        st.error(str(exc))

if "last_result" in st.session_state:
    result = st.session_state.last_result
    summary = result["summary"]
    segments = result["segments"]
    tabs = st.tabs(["📊 Overview", "🧭 Gantt visualizer", "🏁 Algorithm comparison", "📚 Learn & formulas"])

    with tabs[0]:
        st.markdown("### Simulation overview")
        m = st.columns(5)
        m[0].metric("Avg waiting", f'{summary["Average Waiting Time"]:.2f}', help="Average time spent waiting in the ready queue.")
        m[1].metric("Avg turnaround", f'{summary["Average Turnaround Time"]:.2f}')
        m[2].metric("Avg response", f'{summary["Average Response Time"]:.2f}')
        m[3].metric("CPU utilization", f'{summary["CPU Utilization (%)"]:.1f}%')
        m[4].metric("Throughput", f'{summary["Throughput"]:.3f}', help="Completed processes per time unit.")
        st.markdown("### 📋 Process performance table")
        st.dataframe(result["table"], use_container_width=True, hide_index=True)
        csv = result["table"].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download results as CSV", csv, "cpu_scheduling_results.csv", "text/csv")
        st.markdown("### 🧠 Process state summary")
        state = result["table"][["PID", "Completion Time", "Waiting Time", "Turnaround Time"]].copy()
        state.insert(1, "Final State", "Completed")
        st.dataframe(state, use_container_width=True, hide_index=True)

    with tabs[1]:
        st.markdown(f'### 🧭 {result["algorithm"]} execution timeline')
        st.caption("Each coloured block represents a process. Grey blocks indicate CPU idle time.")
        max_step = len(segments)
        step = st.slider("Reveal execution segments", 1, max_step, max_step, key="segment_slider")
        visible = segments[:step]
        fig, ax = plt.subplots(figsize=(13, 3.2))
        cmap = plt.get_cmap("tab20")
        pids = list(dict.fromkeys(s["pid"] for s in segments if s["pid"] is not None))
        colors = {pid: cmap(i % 20) for i, pid in enumerate(pids)}
        for seg in visible:
            pid, start, end = seg["pid"], seg["start"], seg["end"]
            color = "#cbd5e1" if pid is None else colors[pid]
            ax.barh(0, end-start, left=start, height=.58, color=color, edgecolor="white", linewidth=2)
            ax.text((start+end)/2, 0, "IDLE" if pid is None else pid, ha="center", va="center",
                    color="#334155", fontweight="bold", fontsize=9)
            ax.text(start, -.48, str(start), ha="center", va="top", fontsize=8, color="#475569")
        if visible:
            ax.text(visible[-1]["end"], -.48, str(visible[-1]["end"]), ha="center", va="top", fontsize=8, color="#475569")
        ax.set_yticks([])
        ax.set_xlabel("Simulation time")
        ax.set_xlim(0, max(s["end"] for s in segments) or 1)
        ax.set_ylim(-.8, .65)
        ax.grid(axis="x", linestyle=":", alpha=.35)
        ax.set_title("Process execution sequence", color="#312e81", fontweight="bold")
        for side in ["left", "right", "top"]:
            ax.spines[side].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        image_buffer = io.BytesIO()
        fig.savefig(image_buffer, format="png", dpi=180, bbox_inches="tight")
        st.download_button("🖼️ Download Gantt chart (PNG)", image_buffer.getvalue(), "gantt_chart.png", "image/png")
        plt.close(fig)

        st.markdown("### ⏱️ Execution segment details")
        timeline = pd.DataFrame(segments)
        timeline["Duration"] = timeline["end"] - timeline["start"]
        timeline["Process"] = timeline["pid"].fillna("CPU Idle")
        st.dataframe(timeline[["Process", "start", "end", "Duration"]].rename(
            columns={"start":"Start", "end":"End"}), use_container_width=True, hide_index=True)

    with tabs[2]:
        st.markdown("### 🏁 Compare scheduling algorithms")
        st.write("Run every algorithm on the same process set to compare performance.")
        if st.button("Compare all six algorithms", type="primary"):
            try:
                rows = []
                for name, fn in ALGORITHMS.items():
                    item = fn(edited)
                    rows.append({"Algorithm": name, **item["summary"]})
                rr = round_robin(edited, int(quantum))
                rows.append({"Algorithm": "Round Robin", **rr["summary"]})
                st.session_state.comparison_df = pd.DataFrame(rows)
            except Exception as exc:
                st.error(str(exc))
        if "comparison_df" in st.session_state:
            comp = st.session_state.comparison_df
            st.dataframe(comp.round(3), use_container_width=True, hide_index=True)
            chart_col1, chart_col2 = st.columns(2)
            with chart_col1:
                st.markdown("#### Average waiting time")
                st.bar_chart(comp.set_index("Algorithm")[["Average Waiting Time"]], color="#7c3aed")
            with chart_col2:
                st.markdown("#### CPU utilization")
                st.bar_chart(comp.set_index("Algorithm")[["CPU Utilization (%)"]], color="#0d9488")
            best = comp.loc[comp["Average Waiting Time"].idxmin()]
            st.success(f'Lowest average waiting time for this input: {best["Algorithm"]} ({best["Average Waiting Time"]:.2f} time units).')
            st.caption("The best algorithm depends on the workload; a lower waiting time does not automatically mean fairness or the best response time.")

    with tabs[3]:
        st.markdown("### 📚 Learn the operating-system concepts")
        st.markdown("""
| Metric | Formula | Meaning |
|---|---|---|
| Completion Time (CT) | Finish time | When the process completes |
| Turnaround Time (TAT) | CT − AT | Total time in the system |
| Waiting Time (WT) | TAT − BT | Time spent waiting for CPU |
| Response Time (RT) | First start − AT | Delay before first CPU allocation |
| CPU Utilization | Busy time ÷ total time × 100 | Fraction of elapsed time CPU was busy |
| Throughput | Processes completed ÷ total time | Completion rate |
        """)
        st.markdown("### Algorithm guide")
        st.info("**FCFS:** Executes in arrival order. Simple, but long jobs can delay short jobs.")
        st.info("**SJF:** Selects the shortest available job. It can reduce average waiting time, but long jobs may wait.")
        st.info("**SRTF:** Preemptive SJF. A newly arrived process can interrupt the running process if its remaining time is shorter.")
        st.info("**Priority:** Chooses the ready process with the highest priority (smallest number here).")
        st.info("**Preemptive Priority:** A newly arrived higher-priority process can interrupt the current process.")
        st.info("**Round Robin:** Gives each ready process a fixed time quantum, supporting time-sharing and responsiveness.")

else:
    st.info("👆 Configure your processes above, choose an algorithm in the sidebar, and click **Run simulation** to explore the results.")
    st.markdown("### ✨ What you can explore")
    a, b, c = st.columns(3)
    a.metric("6", "Scheduling algorithms")
    b.metric("5", "Performance metrics")
    c.metric("∞", "Custom process scenarios")
    st.caption("Start with the sample processes, then generate a random workload to compare scheduling behaviour.")

st.divider()
st.caption("CPU Scheduling Lab · Operating Systems Mini Project · Python + Streamlit + Pandas + Matplotlib")
