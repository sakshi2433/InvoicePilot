from dataclasses import dataclass
from time import perf_counter


@dataclass(frozen=True)
class TrackingResult:
    operation: str
    cost: float
    latency_seconds: float


class CostTracker:
    def __init__(self, operation: str, cost: float = 0.0) -> None:
        self.operation = operation
        self.cost = cost
        self.result: TrackingResult | None = None
        self._start_time: float | None = None

    def __enter__(self) -> "CostTracker":
        self._start_time = perf_counter()
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        if self._start_time is not None:
            latency = perf_counter() - self._start_time
            self.result = TrackingResult(
                operation=self.operation,
                cost=self.cost,
                latency_seconds=latency,
            )


class CostTrackingContext:
    def __init__(self, operation: str, cost: float = 0.0) -> None:
        self.tracker = CostTracker(operation, cost)

    def __enter__(self) -> CostTracker:
        return self.tracker.__enter__()

    def __exit__(
        self,
        exc_type: object,
        exc_value: object,
        traceback: object,
    ) -> None:
        self.tracker.__exit__(exc_type, exc_value, traceback)
