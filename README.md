# CPU Scheduling Lab

A colourful interactive Operating Systems mini-project for simulating, visualizing, and comparing CPU scheduling algorithms.

## Scheduling algorithms

1. FCFS — First Come First Served (non-preemptive)
2. SJF — Shortest Job First (non-preemptive)
3. SRTF — Shortest Remaining Time First (preemptive SJF)
4. HRRN — Highest Response Ratio Next (non-preemptive)
5. Priority Scheduling (non-preemptive)
6. Priority Scheduling (preemptive)
7. Round Robin — configurable time quantum
8. MLFQ — simplified three-level Multilevel Feedback Queue (quanta 2, 4, 8)

Priority convention: smaller numeric value means higher priority.

## Features

- Editable process input with arrival time, burst time and priority.
- Random workload generator and sample workload reset.
- Colour-coded Gantt chart with CPU idle intervals and segment reveal slider.
- Per-process completion, turnaround, waiting and response times.
- Average and maximum waiting time, waiting-time standard deviation, CPU utilization, throughput, CPU busy/idle time and context-switch count.
- Workload and fairness indicators.
- Compare all supported algorithms on the same workload.
- Round Robin quantum analyzer to study quantum size vs waiting time and context switches.
- Export process metrics as CSV, Gantt chart as PNG and a text report.
- Built-in learning lab with definitions, formulas and algorithm explanations.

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

Open the local URL printed by Streamlit, normally http://localhost:8501.

## Process input fields

| Field | Meaning |
|---|---|
| PID | Unique process identifier |
| Arrival Time (AT) | Time when process enters the ready queue |
| Burst Time (BT) | CPU time required |
| Priority | Smaller number means higher priority |

Arrival time must be a non-negative integer. Burst time and Round Robin quantum must be positive integers.

## Metric formulas

- Turnaround Time = Completion Time − Arrival Time
- Waiting Time = Turnaround Time − Burst Time
- Response Time = First CPU Start − Arrival Time
- CPU Utilization = CPU Busy Time ÷ Total Execution Time × 100
- Throughput = Number of Processes ÷ Total Execution Time

Context switches count transitions directly between different running processes; idle-to-process transitions are excluded.

## MLFQ model assumptions

The included MLFQ is an educational simplified model with three queues. New processes enter Q0. A process that uses its full queue time quantum and remains unfinished is demoted to the next queue. The dashboard lets you configure each queue's time quantum (defaults: 2, 4 and 8). It does not implement periodic priority boosts or configurable I/O blocking.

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
