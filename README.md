# CPU Scheduling Lab

An interactive Operating Systems mini-project for visualizing CPU scheduling algorithms and comparing their performance.

## Features

- Six algorithms: FCFS, non-preemptive SJF, preemptive SRTF, non-preemptive Priority, preemptive Priority, and Round Robin.
- Editable process table and random workload generator.
- Colour-coded Gantt chart with CPU idle intervals and step-by-step segment reveal.
- Completion, turnaround, waiting, and response-time calculations.
- CPU utilization and throughput metrics.
- Compare algorithms on the same workload with performance charts.
- Export process results as CSV and Gantt chart as PNG.
- Built-in learning section with formulas and algorithm explanations.

## Tech stack

Python, Streamlit, Pandas, Matplotlib.

## Run locally

```bash
git clone https://github.com/himani046/CPU-Scheduling-Simulator.git
cd CPU-Scheduling-Simulator
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Process inputs

| Field | Meaning |
|---|---|
| PID | Unique process identifier |
| Arrival Time (AT) | Time when process enters the ready queue |
| Burst Time (BT) | CPU time required |
| Priority | Smaller value means higher priority |

Arrival time must be a non-negative integer. Burst time and Round Robin quantum must be positive integers.

## Metrics

- Turnaround Time = Completion Time − Arrival Time
- Waiting Time = Turnaround Time − Burst Time
- Response Time = First CPU Start − Arrival Time
- CPU Utilization = CPU Busy Time ÷ Total Execution Time × 100
- Throughput = Number of Processes ÷ Total Execution Time

## Project structure

```text
CPU-Scheduling-Simulator/
├── app.py
├── scheduler.py
├── requirements.txt
├── test_scheduler.py
└── README.md
```

## Author

Himani Parmar
