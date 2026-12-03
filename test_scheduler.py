import pandas as pd
import pytest

from scheduler import fcfs, priority_scheduling, round_robin, sjf


@pytest.fixture
def sample():
    return pd.DataFrame([
        {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
        {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 3},
        {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 2},
    ])


def test_fcfs(sample):
    result = fcfs(sample)
    assert result["table"]["Waiting Time"].tolist() == [0, 4, 6, 13]


def test_sjf(sample):
    result = sjf(sample)
    assert result["table"]["Waiting Time"].tolist() == [0, 4, 6, 12]


def test_priority(sample):
    result = priority_scheduling(sample)
    assert result["table"]["Waiting Time"].tolist() == [0, 4, 6, 13]


def test_round_robin(sample):
    result = round_robin(sample, 2)
    assert result["table"]["Completion Time"].tolist() == [16, 7, 22, 20]


def test_idle_gap():
    data = pd.DataFrame([
        {"pid": "P1", "arrival_time": 3, "burst_time": 2, "priority": 1},
        {"pid": "P2", "arrival_time": 8, "burst_time": 1, "priority": 2},
    ])
    result = fcfs(data)
    assert result["segments"][0] == {"pid": None, "start": 0, "end": 3}
    assert result["summary"]["CPU Utilization (%)"] == 30.0


def test_invalid_quantum(sample):
    with pytest.raises(ValueError):
        round_robin(sample, 0)
