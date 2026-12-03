"""CPU scheduling algorithms for the CPU Scheduling Lab.

Priority convention: smaller numeric values mean higher priority.
MLFQ uses three feedback queues with time quanta 2, 4 and 8.
"""
from collections import deque
from typing import Dict, List, Tuple

import pandas as pd


def validate_processes(processes: pd.DataFrame) -> List[dict]:
    required = {"pid", "arrival_time", "burst_time", "priority"}
    missing = required.difference(processes.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    rows = processes[["pid", "arrival_time", "burst_time", "priority"]].to_dict("records")
    if not rows:
        raise ValueError("Add at least one process.")

    clean, seen = [], set()
    for row in rows:
        pid = str(row["pid"]).strip()
        if not pid or pid.lower() == "nan":
            raise ValueError("Process IDs cannot be empty.")
        if pid in seen:
            raise ValueError(f"Duplicate process ID: {pid}")
        seen.add(pid)
        values = {}
        for key in ("arrival_time", "burst_time", "priority"):
            try:
                value = int(row[key])
                if float(row[key]) != value:
                    raise ValueError
            except (TypeError, ValueError, OverflowError):
                raise ValueError(f"{key.replace('_', ' ').title()} for {pid} must be an integer.")
            values[key] = value
        if values["arrival_time"] < 0:
            raise ValueError("Arrival time cannot be negative.")
        if values["burst_time"] <= 0:
            raise ValueError("Burst time must be greater than zero.")
        clean.append({"pid": pid, **values})
    return sorted(clean, key=lambda p: (p["arrival_time"], p["pid"]))


def _append_segment(segments: List[dict], pid, start: int, end: int, level=None) -> None:
    if end <= start:
        return
    if segments and segments[-1]["pid"] == pid and segments[-1]["end"] == start and segments[-1].get("queue") == level:
        segments[-1]["end"] = end
    else:
        segments.append({"pid": pid, "start": start, "end": end, "queue": level})


def _metrics(processes: List[dict], segments: List[dict], algorithm: str) -> Tuple[pd.DataFrame, dict]:
    starts: Dict[str, int] = {}
    finishes: Dict[str, int] = {}
    for seg in segments:
        pid = seg["pid"]
        if pid is None:
            continue
        starts[pid] = min(starts.get(pid, seg["start"]), seg["start"])
        finishes[pid] = seg["end"]

    rows = []
    for p in processes:
        pid = p["pid"]
        completion = finishes[pid]
        turnaround = completion - p["arrival_time"]
        rows.append({
            "PID": pid,
            "Arrival Time": p["arrival_time"],
            "Burst Time": p["burst_time"],
            "Priority": p["priority"],
            "First CPU Start": starts[pid],
            "Completion Time": completion,
            "Turnaround Time": turnaround,
            "Waiting Time": turnaround - p["burst_time"],
            "Response Time": starts[pid] - p["arrival_time"],
        })
    table = pd.DataFrame(rows)
    total_time = max((s["end"] for s in segments), default=0)
    busy_time = sum(s["end"] - s["start"] for s in segments if s["pid"] is not None)
    idle_time = total_time - busy_time
    context_switches = sum(
        1 for previous, current in zip(segments, segments[1:])
        if previous["pid"] is not None
        and current["pid"] is not None
        and previous["pid"] != current["pid"]
    )
    avg_wait = float(table["Waiting Time"].mean())
    wait_std = float(table["Waiting Time"].std(ddof=0))
    summary = {
        "Algorithm": algorithm,
        "Average Waiting Time": avg_wait,
        "Average Turnaround Time": float(table["Turnaround Time"].mean()),
        "Average Response Time": float(table["Response Time"].mean()),
        "Maximum Waiting Time": int(table["Waiting Time"].max()),
        "Waiting Time Std Dev": wait_std,
        "CPU Utilization (%)": (busy_time / total_time * 100) if total_time else 0.0,
        "Throughput": (len(processes) / total_time) if total_time else 0.0,
        "Context Switches": context_switches,
        "CPU Busy Time": busy_time,
        "CPU Idle Time": idle_time,
        "Total Execution Time": total_time,
    }
    return table, summary


def _result(processes: List[dict], segments: List[dict], algorithm: str) -> dict:
    table, summary = _metrics(processes, segments, algorithm)
    return {"algorithm": algorithm, "segments": segments, "table": table, "summary": summary}


def _non_preemptive(processes: List[dict], algorithm: str) -> dict:
    pending, segments, time = processes[:], [], 0
    while pending:
        ready = [p for p in pending if p["arrival_time"] <= time]
        if not ready:
            next_arrival = min(p["arrival_time"] for p in pending)
            _append_segment(segments, None, time, next_arrival)
            time = next_arrival
            ready = [p for p in pending if p["arrival_time"] <= time]
        if algorithm == "FCFS":
            chosen = min(ready, key=lambda p: (p["arrival_time"], p["pid"]))
        elif algorithm == "SJF":
            chosen = min(ready, key=lambda p: (p["burst_time"], p["arrival_time"], p["pid"]))
        elif algorithm == "Priority":
            chosen = min(ready, key=lambda p: (p["priority"], p["arrival_time"], p["pid"]))
        else:  # HRRN: (waiting + burst) / burst
            chosen = max(
                ready,
                key=lambda p: ((time - p["arrival_time"] + p["burst_time"]) / p["burst_time"],
                               -p["arrival_time"], p["pid"]),
            )
        start = time
        time += chosen["burst_time"]
        _append_segment(segments, chosen["pid"], start, time)
        pending.remove(chosen)
    return _result(processes, segments, algorithm)


def _preemptive(processes: List[dict], algorithm: str) -> dict:
    remaining = {p["pid"]: p["burst_time"] for p in processes}
    segments, time, completed = [], 0, 0
    while completed < len(processes):
        ready = [p for p in processes if p["arrival_time"] <= time and remaining[p["pid"]] > 0]
        if not ready:
            next_arrival = min(p["arrival_time"] for p in processes if remaining[p["pid"]] > 0)
            _append_segment(segments, None, time, next_arrival)
            time = next_arrival
            continue
        if algorithm == "SRTF":
            chosen = min(ready, key=lambda p: (remaining[p["pid"]], p["arrival_time"], p["pid"]))
        else:
            chosen = min(ready, key=lambda p: (p["priority"], p["arrival_time"], p["pid"]))
        pid = chosen["pid"]
        _append_segment(segments, pid, time, time + 1)
        remaining[pid] -= 1
        time += 1
        if remaining[pid] == 0:
            completed += 1
    return _result(processes, segments, algorithm)


def fcfs(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "FCFS")


def sjf(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "SJF")


def hrrn(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "HRRN")


def priority_scheduling(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "Priority (Non-preemptive)")


def srtf(processes: pd.DataFrame) -> dict:
    return _preemptive(validate_processes(processes), "SRTF")


def preemptive_priority(processes: pd.DataFrame) -> dict:
    return _preemptive(validate_processes(processes), "Priority (Preemptive)")


def round_robin(processes: pd.DataFrame, quantum: int) -> dict:
    clean = validate_processes(processes)
    if not isinstance(quantum, int) or quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")
    pending = sorted(clean, key=lambda p: (p["arrival_time"], p["pid"]))
    remaining = {p["pid"]: p["burst_time"] for p in pending}
    ready, segments, time, index = deque(), [], 0, 0
    while index < len(pending) or ready:
        if not ready:
            if index < len(pending) and time < pending[index]["arrival_time"]:
                next_arrival = pending[index]["arrival_time"]
                _append_segment(segments, None, time, next_arrival)
                time = next_arrival
            while index < len(pending) and pending[index]["arrival_time"] <= time:
                ready.append(pending[index])
                index += 1
        current = ready.popleft()
        pid = current["pid"]
        duration = min(quantum, remaining[pid])
        start = time
        time += duration
        remaining[pid] -= duration
        _append_segment(segments, pid, start, time)
        while index < len(pending) and pending[index]["arrival_time"] <= time:
            ready.append(pending[index])
            index += 1
        if remaining[pid] > 0:
            ready.append(current)
    return _result(clean, segments, f"Round Robin (q={quantum})")


def mlfq(processes: pd.DataFrame, quanta=(2, 4, 8)) -> dict:
    """Three-level MLFQ: new jobs enter Q0; unfinished jobs are demoted."""
    clean = validate_processes(processes)
    if len(quanta) != 3 or any((not isinstance(q, int) or q <= 0) for q in quanta):
        raise ValueError("MLFQ requires three positive integer time quanta.")
    pending = sorted(clean, key=lambda p: (p["arrival_time"], p["pid"]))
    remaining = {p["pid"]: p["burst_time"] for p in pending}
    queues = [deque(), deque(), deque()]
    level = {p["pid"]: 0 for p in pending}
    time = index = completed = 0
    segments = []
    while completed < len(pending):
        while index < len(pending) and pending[index]["arrival_time"] <= time:
            queues[0].append(pending[index])
            index += 1
        active_level = next((i for i, q in enumerate(queues) if q), None)
        if active_level is None:
            next_arrival = pending[index]["arrival_time"]
            _append_segment(segments, None, time, next_arrival)
            time = next_arrival
            continue
        process = queues[active_level].popleft()
        pid = process["pid"]
        duration = min(quanta[active_level], remaining[pid])
        start = time
        time += duration
        remaining[pid] -= duration
        _append_segment(segments, pid, start, time, active_level)
        while index < len(pending) and pending[index]["arrival_time"] <= time:
            queues[0].append(pending[index])
            index += 1
        if remaining[pid] > 0:
            new_level = min(active_level + 1, len(queues) - 1)
            level[pid] = new_level
            queues[new_level].append(process)
        else:
            completed += 1
    return _result(clean, segments, f"MLFQ (quanta {quanta[0]}/{quanta[1]}/{quanta[2]})")


ALGORITHMS = {
    "FCFS": fcfs,
    "SJF (Non-preemptive)": sjf,
    "SRTF (Preemptive)": srtf,
    "HRRN": hrrn,
    "Priority (Non-preemptive)": priority_scheduling,
    "Priority (Preemptive)": preemptive_priority,
}
