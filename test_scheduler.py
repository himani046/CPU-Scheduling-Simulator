import pandas as pd
import pytest

from scheduler import (
    ALGORITHMS, fcfs, priority_scheduling, round_robin, sjf, srtf,
    preemptive_priority,
)


@pytest.fixture
def sample():
    return pd.DataFrame([
        {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
        {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 3},
        {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 2},
    ])


def test_fcfs_waiting_times(sample):
    assert fcfs(sample)["table"]["Waiting Time"].tolist() == [0, 4, 6, 13]


def test_sjf_waiting_times(sample):
    assert sjf(sample)["table"]["Waiting Time"].tolist() == [0, 4, 12, 5]


def test_priority_waiting_times(sample):
    assert priority_scheduling(sample)["table"]["Waiting Time"].tolist() == [0, 4, 12, 5]


def test_round_robin_completion_times(sample):
    assert round_robin(sample, 2)["table"]["Completion Time"].tolist() == [16, 11, 22, 20]


def test_preemptive_algorithms_complete_all_processes(sample):
    for result in (srtf(sample), preemptive_priority(sample)):
        assert len(result["table"]) == len(sample)
        assert (result["table"]["Completion Time"] > 0).all()


def test_all_six_algorithms_are_available():
    assert len(ALGORITHMS) == 5  # Round Robin is parameterized separately


def test_idle_gap_and_cpu_utilization():
    data = pd.DataFrame([
        {"pid": "P1", "arrival_time": 3, "burst_time": 2, "priority": 1},
        {"pid": "P2", "arrival_time": 8, "burst_time": 1, "priority": 2},
    ])
    result = fcfs(data)
    assert result["segments"][0] == {"pid": None, "start": 0, "end": 3}
    assert result["summary"]["CPU Utilization (%)"] == pytest.approx(100 / 3)


def test_invalid_quantum(sample):
    with pytest.raises(ValueError):
        round_robin(sample, 0)
