import time

import pytest

from app.domain.tracking import (
    CostTracker,
    CostTrackingContext,
    TrackingResult,
)


def test_cost_tracker_records_operation_and_cost() -> None:
    with CostTracker("invoice_extraction", cost=0.05) as tracker:
        time.sleep(0.01)

    assert tracker.result is not None
    assert tracker.result.operation == "invoice_extraction"
    assert tracker.result.cost == 0.05
    assert tracker.result.latency_seconds > 0


def test_cost_tracker_records_result_after_exception() -> None:
    tracker = CostTracker("failing_operation")

    with pytest.raises(ValueError):
        with tracker:
            raise ValueError("Something went wrong")

    assert tracker.result is not None
    assert tracker.result.operation == "failing_operation"


def test_tracking_result_is_immutable() -> None:
    result = TrackingResult(
        operation="test",
        cost=0.1,
        latency_seconds=0.5,
    )

    with pytest.raises(AttributeError):
        result.cost = 0.2  # type: ignore[misc]


def test_class_based_context_manager() -> None:
    with CostTrackingContext("class_based", cost=0.10) as tracker:
        time.sleep(0.01)

    assert tracker.result is not None
    assert tracker.result.operation == "class_based"
    assert tracker.result.cost == 0.10
    assert tracker.result.latency_seconds > 0
