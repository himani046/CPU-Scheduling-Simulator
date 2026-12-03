import pandas as pd
import pytest

from scheduler import (
    ALGORITHMS, fcfs, hrrn, mlfq, preemptive_priority,
    priority_scheduling, round_robin, sjf, srtf,
)


@pytest.fixture
def sample():
    return pd.DataFrame([
        {"pid":"P1","arrival_time":0,"burst_time":5,"priority":2},
        {"pid":"P2","arrival_time":1,"burst_time":3,"priority":1},
        {"pid":"P3","arrival_time":2,"burst_time":8,"priority":3},
        {"pid":"P4","arrival_time":3,"burst_time":6,"priority":2},
    ])


def test_fcfs_completes_every_process(sample):
    result = fcfs(sample)
    assert len(result["table"]) == 4
    assert result["table"]["Waiting Time"].tolist() == [0,4,6,13]


def test_sjf_and_hrrn(sample):
    assert len(sjf(sample)["table"]) == 4
    assert len(hrrn(sample)["table"]) == 4


def test_preemptive_algorithms(sample):
    for result in (srtf(sample),preemptive_priority(sample)):
        assert len(result["table"]) == 4
        assert (result["table"]["Completion Time"] > 0).all()


def test_round_robin(sample):
    result = round_robin(sample,2)
    assert len(result["table"]) == 4
    assert result["summary"]["Context Switches"] >= 1


def test_mlfq(sample):
    result = mlfq(sample)
    assert len(result["table"]) == 4
    assert all(p["Completion Time"] > 0 for _,p in result["table"].iterrows())


def test_idle_time():
    data = pd.DataFrame([
        {"pid":"P1","arrival_time":3,"burst_time":2,"priority":1},
        {"pid":"P2","arrival_time":8,"burst_time":1,"priority":2},
    ])
    result = fcfs(data)
    assert result["summary"]["CPU Idle Time"] == 6
    assert result["summary"]["CPU Utilization (%)"] == pytest.approx(3/9*100)


def test_quantum_validation(sample):
    with pytest.raises(ValueError):
        round_robin(sample,0)


def test_algorithm_registry():
    assert len(ALGORITHMS) == 6
