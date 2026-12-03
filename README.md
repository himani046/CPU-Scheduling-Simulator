# CPU Scheduling Simulator

An interactive Operating Systems mini-project that demonstrates CPU process scheduling algorithms using Python and Streamlit.

## Features

- **FCFS** — First Come First Served (non-preemptive)
- **SJF** — Shortest Job First (non-preemptive)
- **Priority Scheduling** — non-preemptive; smaller priority value means higher priority
- **Round Robin** — preemptive scheduling with a configurable time quantum
- Editable process table with process ID, arrival time, burst time and priority
- Gantt chart showing execution order and CPU idle intervals
- Per-process completion, turnaround, waiting and response times
- Average waiting, turnaround and response times, CPU utilization and throughput
- Algorithm comparison and CSV export

## Tech stack

Python, Streamlit, Pandas and Matplotlib.

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/himani046/CPU-Scheduling-Simulator.git
cd CPU-Scheduling-Simulator
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
streamlit run app.py
```

Streamlit prints a local URL (usually http://localhost:8501) to open in your browser.

## Input definitions

| Field | Meaning |
|---|---|
| Process ID | Unique name such as P1 or P2 |
| Arrival Time | Time at which the process enters the ready queue |
| Burst Time | CPU time required by the process |
| Priority | Smaller number means higher priority (used by Priority Scheduling) |

All arrival times must be non-negative integers. Burst times and Round Robin quantum must be positive integers.

## Metric definitions

- **Completion Time (CT):** Time at which a process finishes.
- **Turnaround Time (TAT):** CT − Arrival Time.
- **Waiting Time (WT):** TAT − Burst Time.
- **Response Time (RT):** First CPU start − Arrival Time.
- **CPU Utilization:** Busy CPU time ÷ total elapsed simulation time × 100.
- **Throughput:** Number of completed processes ÷ total elapsed simulation time.

## Scheduling notes

- FCFS, SJF and Priority are implemented as non-preemptive algorithms.
- Round Robin is preemptive. Newly arrived processes join the ready queue before the just-executed process is requeued.
- When the CPU is idle, the Gantt chart includes an Idle segment.

## Project structure

```text
CPU-Scheduling-Simulator/
├── app.py
├── scheduler.py
├── requirements.txt
└── README.md
```

## Future enhancements

- Preemptive SJF (Shortest Remaining Time First)
- Preemptive Priority Scheduling
- Export Gantt chart as an image
- Dark / light theme toggle

## Author

Himani Parmar
