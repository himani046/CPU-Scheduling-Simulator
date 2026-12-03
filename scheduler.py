"""CPU scheduling algorithms and performance metrics."""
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
                number = int(row[key])
                if float(row[key]) != number:
                    raise ValueError
            except (TypeError, ValueError, OverflowError):
                raise ValueError(f"{key.replace('_', ' ').title()} for {pid} must be an integer.")
            values[key] = number
        if values["arrival_time"] < 0:
            raise ValueError("Arrival time cannot be negative.")
        if values["burst_time"] <= 0:
            raise ValueError("Burst time must be greater than zero.")
        clean.append({"pid": pid, **values})
    return sorted(clean, key=lambda p: (p["arrival_time"], p["pid"]))


def _append_segment(segments: List[dict], pid, start: int, end: int) -> None:
    if end <= start:
        return
    if segments and segments[-1]["pid"] == pid and segments[-1]["end"] == start:
        segments[-1]["end"] = end
    else:
        segments.append({"pid": pid, "start": start, "end": end})


def _metrics(processes: List[dict], segments: List[dict]) -> Tuple[pd.DataFrame, dict]:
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
    result = pd.DataFrame(rows)
    total_time = max((s["end"] for s in segments), default=0)
    busy_time = sum(s["end"] - s["start"] for s in segments if s["pid"] is not None)
    summary = {
        "Average Waiting Time": result["Waiting Time"].mean(),
        "Average Turnaround Time": result["Turnaround Time"].mean(),
        "Average Response Time": result["Response Time"].mean(),
        "CPU Utilization (%)": (busy_time / total_time * 100) if total_time else 0.0,
        "Throughput": (len(processes) / total_time) if total_time else 0.0,
        "Total Execution Time": total_time,
        "CPU Busy Time": busy_time,
    }
    return result, summary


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
        else:
            chosen = min(ready, key=lambda p: (p["priority"], p["arrival_time"], p["pid"]))
        start = time
        time += chosen["burst_time"]
        _append_segment(segments, chosen["pid"], start, time)
        pending.remove(chosen)
    table, summary = _metrics(processes, segments)
    return {"algorithm": algorithm, "segments": segments, "table": table, "summary": summary}


def _preemptive(processes: List[dict], algorithm: str) -> dict:
    remaining = {p["pid"]: p["burst_time"] for p in processes}
    by_pid = {p["pid"]: p for p in processes}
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
    table, summary = _metrics(processes, segments)
    return {"algorithm": algorithm, "segments": segments, "table": table, "summary": summary}


def fcfs(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "FCFS")


def sjf(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "SJF")


def priority_scheduling(processes: pd.DataFrame) -> dict:
    return _non_preemptive(validate_processes(processes), "Priority")


def srtf(processes: pd.DataFrame) -> dict:
    return _preemptive(validate_processes(processes), "SRTF")


def preemptive_priority(processes: pd.DataFrame) -> dict:
    return _preemptive(validate_processes(processes), "Preemptive Priority")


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
        run_for = min(quantum, remaining[pid])
        start = time
        time += run_for
        remaining[pid] -= run_for
        _append_segment(segments, pid, start, time)
        while index < len(pending) and pending[index]["arrival_time"] <= time:
            ready.append(pending[index])
            index += 1
        if remaining[pid] > 0:
            ready.append(current)
    table, summary = _metrics(clean, segments)
    return {"algorithm": "Round Robin", "segments": segments, "table": table, "summary": summary}


ALGORITHMS = {
    "FCFS": fcfs,
    "SJF (Non-preemptive)": sjf,
    "SRTF (Preemptive SJF)": srtf,
    "Priority (Non-preemptive)": priority_scheduling,
    "Priority (Preemptive)": preemptive_priority,
}
