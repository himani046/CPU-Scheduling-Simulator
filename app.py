import io
import random

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from scheduler import ALGORITHMS, mlfq, round_robin

st.set_page_config(page_title="CPU Scheduling Lab", page_icon="⚡", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#f5f7ff 0%,#eef6ff 48%,#fbf3ff 100%);}
.block-container {padding-top:1.5rem;max-width:1500px;}
.hero {padding:1.7rem 2rem;border-radius:22px;color:white;background:linear-gradient(110deg,#4338ca,#7c3aed 55%,#db2777);box-shadow:0 12px 32px rgba(79,70,229,.20);margin-bottom:1.2rem;}
.hero h1 {color:white;font-size:2.35rem;font-weight:800;margin:0;}
.hero p {color:#ede9fe;margin:.45rem 0 0;}
div[data-testid="stMetric"] {background:white;border:1px solid #e5e7eb;padding:14px 16px;border-radius:16px;box-shadow:0 4px 14px rgba(30,41,59,.05);}
div[data-testid="stMetricValue"] {color:#312e81;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#eef2ff,#fdf2f8);}
div.stButton>button[kind="primary"] {background:linear-gradient(90deg,#4f46e5,#9333ea);border:0;color:white;}
h2,h3 {color:#312e81;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>⚡ CPU Scheduling Lab</h1>
<p>An interactive Operating Systems laboratory · Visualize · Experiment · Compare · Learn</p>
</div>
""", unsafe_allow_html=True)

SAMPLE = [
    {"pid":"P1","arrival_time":0,"burst_time":5,"priority":2},
    {"pid":"P2","arrival_time":1,"burst_time":3,"priority":1},
    {"pid":"P3","arrival_time":2,"burst_time":8,"priority":3},
    {"pid":"P4","arrival_time":3,"burst_time":6,"priority":2},
]
ALGORITHM_NAMES = list(ALGORITHMS) + ["Round Robin", "MLFQ"]
if "process_data" not in st.session_state:
    st.session_state.process_data = pd.DataFrame(SAMPLE)

with st.sidebar:
    st.markdown("## 🎛️ Simulation controls")
    algorithm = st.selectbox("Scheduling algorithm", ALGORITHM_NAMES)
    quantum = st.number_input("Round Robin time quantum", 1, 30, 2) if algorithm == "Round Robin" else 2
    if algorithm == "MLFQ":
        st.caption("Set the time quantum for each feedback queue.")
        q0 = st.number_input("Q0 quantum", 1, 10, 2)
        q1 = st.number_input("Q1 quantum", 2, 20, 4)
        q2 = st.number_input("Q2 quantum", 3, 30, 8)
        mlfq_quanta = (int(q0), int(q1), int(q2))
    else:
        mlfq_quanta = (2, 4, 8)
    st.caption("Priority rule: smaller number = higher priority.")
    st.divider()
    st.markdown("### 🎲 Workload generator")
    count = st.slider("Number of processes", 3, 15, 5)
    max_arrival = st.slider("Maximum arrival time", 0, 20, 6)
    max_burst = st.slider("Maximum burst time", 2, 25, 12)
    if st.button("Generate random workload", use_container_width=True):
        st.session_state.pop("process_editor", None)
        st.session_state.process_data = pd.DataFrame([
            {"pid":f"P{i+1}","arrival_time":random.randint(0,max_arrival),
             "burst_time":random.randint(1,max_burst),"priority":random.randint(1,5)}
            for i in range(count)
        ])
        for key in ("last_result","comparison_df","quantum_df"):
            st.session_state.pop(key,None)
    if st.button("Restore sample workload", use_container_width=True):
        st.session_state.pop("process_editor", None)
        st.session_state.process_data = pd.DataFrame(SAMPLE)
        for key in ("last_result","comparison_df","quantum_df"):
            st.session_state.pop(key,None)
    st.divider()
    st.caption("Tip: Try workloads with one long process and several short processes to observe the convoy effect and response-time differences.")

st.markdown("### 🧩 1 · Configure the process workload")
st.write("Edit the table, add or delete rows, then select an algorithm and run the simulation.")
edited = st.data_editor(
    st.session_state.process_data, num_rows="dynamic", use_container_width=True,
    hide_index=True, key="process_editor",
    column_config={
        "pid":st.column_config.TextColumn("Process ID",required=True),
        "arrival_time":st.column_config.NumberColumn("Arrival Time",min_value=0,step=1,required=True),
        "burst_time":st.column_config.NumberColumn("Burst Time",min_value=1,step=1,required=True),
        "priority":st.column_config.NumberColumn("Priority · 1 is highest",step=1,required=True),
    },
)
st.session_state.process_data = edited
c1,c2 = st.columns([1,4])
with c1:
    run_clicked = st.button("▶ Run simulation",type="primary",use_container_width=True)
with c2:
    st.caption("All times are integer time units. Priority is used only by Priority Scheduling algorithms.")

if run_clicked:
    try:
        if edited.empty:
            raise ValueError("Add at least one process.")
        if algorithm == "Round Robin":
            result = round_robin(edited,int(quantum))
        elif algorithm == "MLFQ":
            result = mlfq(edited, quanta=mlfq_quanta)
        else:
            result = ALGORITHMS[algorithm](edited)
        st.session_state.last_result = result
        st.session_state.last_algorithm = algorithm
        for key in ("comparison_df","quantum_df"):
            st.session_state.pop(key,None)
    except Exception as exc:
        st.error(str(exc))

if "last_result" not in st.session_state:
    st.info("Choose an algorithm and click **Run simulation** to start exploring.")
    a,b,c,d = st.columns(4)
    a.metric("8","Scheduling strategies")
    b.metric("12+","Performance indicators")
    c.metric("2","Export formats")
    d.metric("∞","Custom workloads")
else:
    result = st.session_state.last_result
    summary = result["summary"]
    segments = result["segments"]
    tabs = st.tabs(["📊 Dashboard","🧭 Gantt timeline","🔬 Deep analysis","🏆 Compare algorithms","📚 OS learning lab"])
    with tabs[0]:
        st.markdown(f'### Results · {result["algorithm"]}')
        cols = st.columns(5)
        cols[0].metric("Avg waiting",f'{summary["Average Waiting Time"]:.2f}')
        cols[1].metric("Avg turnaround",f'{summary["Average Turnaround Time"]:.2f}')
        cols[2].metric("Avg response",f'{summary["Average Response Time"]:.2f}')
        cols[3].metric("CPU utilization",f'{summary["CPU Utilization (%)"]:.1f}%')
        cols[4].metric("Throughput",f'{summary["Throughput"]:.3f}')
        cols = st.columns(4)
        cols[0].metric("Context switches",str(summary["Context Switches"]))
        cols[1].metric("CPU busy time",str(summary["CPU Busy Time"]))
        cols[2].metric("CPU idle time",str(summary["CPU Idle Time"]))
        cols[3].metric("Maximum wait",str(summary["Maximum Waiting Time"]))
        st.markdown("### 📋 Process-wise performance")
        st.dataframe(result["table"],use_container_width=True,hide_index=True)
        csv = result["table"].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download process metrics (CSV)",csv,"process_metrics.csv","text/csv")
        report = [f'CPU Scheduling Lab report',f'Algorithm: {result["algorithm"]}',""]
        report += [f'{key}: {value}' for key,value in summary.items()]
        report += ["","Process metrics:",result["table"].to_string(index=False)]
        st.download_button("📄 Download text report", "\n".join(report).encode("utf-8"),"scheduling_report.txt","text/plain")
        waits = result["table"][["PID","Waiting Time","Response Time","Turnaround Time"]].set_index("PID")
        st.markdown("### 📈 Per-process metric comparison")
        st.bar_chart(waits)

    with tabs[1]:
        st.markdown("### 🧭 Execution timeline")
        st.caption("Each coloured block represents a process. Grey blocks are idle CPU time.")
        reveal = st.slider("Reveal execution segments",1,len(segments),len(segments),key="reveal_segments")
        visible = segments[:reveal]
        fig,ax = plt.subplots(figsize=(14,3.3))
        cmap = plt.get_cmap("tab20")
        pids = list(dict.fromkeys(s["pid"] for s in segments if s["pid"] is not None))
        colors = {pid:cmap(i%20) for i,pid in enumerate(pids)}
        for seg in visible:
            pid,start,end = seg["pid"],seg["start"],seg["end"]
            color = "#cbd5e1" if pid is None else colors[pid]
            ax.barh(0,end-start,left=start,height=.58,color=color,edgecolor="white",linewidth=2)
            label = "IDLE" if pid is None else pid
            if end-start >= .7:
                ax.text((start+end)/2,0,label,ha="center",va="center",fontweight="bold",fontsize=9,color="#1e293b")
            ax.text(start,-.48,str(start),ha="center",va="top",fontsize=8,color="#475569")
        if visible:
            ax.text(visible[-1]["end"],-.48,str(visible[-1]["end"]),ha="center",va="top",fontsize=8,color="#475569")
        ax.set_yticks([])
        ax.set_xlabel("Simulation time")
        ax.set_xlim(0,max(s["end"] for s in segments) or 1)
        ax.set_ylim(-.8,.65)
        ax.grid(axis="x",linestyle=":",alpha=.35)
        ax.set_title("CPU execution sequence",color="#312e81",fontweight="bold")
        for side in ("left","right","top"):
            ax.spines[side].set_visible(False)
        fig.tight_layout()
        st.pyplot(fig,use_container_width=True)
        buf = io.BytesIO()
        fig.savefig(buf,format="png",dpi=180,bbox_inches="tight")
        st.download_button("🖼️ Download Gantt chart (PNG)",buf.getvalue(),"gantt_chart.png","image/png")
        plt.close(fig)
        timeline = pd.DataFrame(segments)
        timeline["Duration"] = timeline["end"]-timeline["start"]
        timeline["Process"] = timeline["pid"].fillna("CPU Idle")
        if "queue" in timeline.columns and timeline["queue"].notna().any():
            timeline["Queue"] = timeline["queue"].apply(lambda x: f"Q{int(x)}" if pd.notna(x) else "—")
        st.markdown("### Segment-by-segment execution log")
        st.dataframe(timeline,use_container_width=True,hide_index=True)

    with tabs[2]:
        st.markdown("### 🔬 Workload and fairness analysis")
        table = result["table"]
        x,y,z = st.columns(3)
        x.metric("Shortest waiting process",str(table.loc[table["Waiting Time"].idxmin(),"PID"]))
        y.metric("Longest waiting process",str(table.loc[table["Waiting Time"].idxmax(),"PID"]))
        z.metric("Waiting-time spread",f'{summary["Waiting Time Std Dev"]:.2f}')
        st.markdown("#### CPU time composition")
        cpu_df = pd.DataFrame({"Time":[summary["CPU Busy Time"],summary["CPU Idle Time"]]},index=["Busy","Idle"])
        st.bar_chart(cpu_df)
        st.markdown("#### Process completion order")
        completion = table.sort_values("Completion Time")[["PID","Completion Time","Waiting Time"]]
        st.dataframe(completion,use_container_width=True,hide_index=True)
        if summary["Maximum Waiting Time"] > 2*max(1,summary["Average Waiting Time"]):
            st.warning("One or more processes wait considerably longer than the average. Inspect the workload for possible unfairness or starvation risk.")
        else:
            st.success("No extreme waiting-time outlier is detected by this simple comparison. This is not a formal starvation guarantee.")
        st.caption("Waiting-time standard deviation measures how unevenly waiting time is distributed; it is a descriptive fairness indicator, not a complete fairness proof.")

    with tabs[3]:
        st.markdown("### 🏆 Compare scheduling strategies")
        st.write("Run every supported strategy against the same process workload.")
        if st.button("Compare all 8 strategies",type="primary"):
            try:
                rows = [fn(edited)["summary"] for fn in ALGORITHMS.values()]
                rows.append(round_robin(edited,int(quantum))["summary"])
                rows.append(mlfq(edited)["summary"])
                st.session_state.comparison_df = pd.DataFrame(rows)
            except Exception as exc:
                st.error(str(exc))
        if "comparison_df" in st.session_state:
            comp = st.session_state.comparison_df
            st.dataframe(comp.round(3),use_container_width=True,hide_index=True)
            left,right = st.columns(2)
            with left:
                st.markdown("#### Average waiting time")
                st.bar_chart(comp.set_index("Algorithm")[["Average Waiting Time"]],color="#7c3aed")
            with right:
                st.markdown("#### CPU utilization")
                st.bar_chart(comp.set_index("Algorithm")[["CPU Utilization (%)"]],color="#0d9488")
            best = comp.loc[comp["Average Waiting Time"].idxmin()]
            st.success(f'Lowest average waiting time for this workload: {best["Algorithm"]} ({best["Average Waiting Time"]:.2f}).')
            st.caption("A low average waiting time is only one objective. Also consider response time, fairness, context switches and workload type.")
        st.divider()
        st.markdown("### ⏳ Round Robin quantum analyzer")
        st.write("Measure how changing the time quantum affects waiting time and context-switch count.")
        max_q = st.slider("Maximum quantum to test",2,12,8,key="max_quantum")
        if st.button("Analyze Round Robin quantum values"):
            try:
                rows = [round_robin(edited,q)["summary"] for q in range(1,max_q+1)]
                st.session_state.quantum_df = pd.DataFrame(rows)
            except Exception as exc:
                st.error(str(exc))
        if "quantum_df" in st.session_state:
            qdf = st.session_state.quantum_df
            st.dataframe(qdf[["Algorithm","Average Waiting Time","Average Response Time","Context Switches"]].round(3),use_container_width=True,hide_index=True)
            st.line_chart(qdf.set_index("Algorithm")[["Average Waiting Time","Context Switches"]])

    with tabs[4]:
        st.markdown("### 📚 Operating Systems learning lab")
        st.markdown("""
| Metric | Formula | Interpretation |
|---|---|---|
| Completion Time (CT) | Finish time | When a process finishes |
| Turnaround Time (TAT) | CT − AT | Total time in the system |
| Waiting Time (WT) | TAT − BT | Time spent waiting for CPU |
| Response Time (RT) | First CPU start − AT | Delay before first CPU allocation |
| CPU Utilization | Busy time ÷ total time × 100 | Share of elapsed time CPU was busy |
| Throughput | Completed processes ÷ total time | Completion rate |
        """)
        with st.expander("FCFS · First Come First Served"):
            st.write("Runs processes in arrival order. It is simple and non-preemptive, but a long process can make short processes wait (convoy effect).")
        with st.expander("SJF · Shortest Job First"):
            st.write("Chooses the shortest available CPU burst. It can minimize average waiting time when burst lengths are known, but long jobs may wait.")
        with st.expander("SRTF · Shortest Remaining Time First"):
            st.write("Preemptive version of SJF. A newly arrived process can take the CPU if its remaining burst is shorter than the running process's remaining time.")
        with st.expander("HRRN · Highest Response Ratio Next"):
            st.write("Chooses the largest response ratio: (Waiting Time + Burst Time) / Burst Time. The ratio increases with waiting time, helping reduce starvation compared with SJF.")
        with st.expander("Priority Scheduling"):
            st.write("The process with the best priority value runs first. Preemptive priority can interrupt a running process; non-preemptive priority waits for the current process to finish. Aging is a common technique to reduce starvation.")
        with st.expander("Round Robin"):
            st.write("Each ready process receives a fixed time quantum in cyclic order. A very small quantum increases context switching; a very large quantum behaves more like FCFS.")
        with st.expander("MLFQ · Multilevel Feedback Queue"):
            st.write("New jobs enter the highest-priority queue. Jobs using their full time slice are demoted to lower-priority queues with larger quanta. This simplified implementation uses three queues with quanta 2, 4 and 8.")
        st.info("Context switches are counted when execution moves directly from one process to a different process. Idle-to-process transitions are not counted as process-to-process context switches.")

st.divider()
st.caption("CPU Scheduling Lab · Operating Systems Mini Project · Python · Streamlit · Pandas · Matplotlib")
