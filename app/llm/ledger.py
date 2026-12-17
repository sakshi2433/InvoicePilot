from dataclasses import dataclass, field


@dataclass(frozen=True)
class CallRecord:
    operation: str
    model: str
    latency_seconds: float
    input_tokens: int | None
    output_tokens: int | None
    cost: float | None
    time_to_first_token: float | None
    success: bool


@dataclass
class UsageLedger:
    records: list[CallRecord] = field(default_factory=list)

    def add(self, record: CallRecord) -> None:
        self.records.append(record)

    @property
    def total_cost(self) -> float:
        return sum(record.cost or 0.0 for record in self.records)

    @property
    def total_input_tokens(self) -> int:
        return sum(record.input_tokens or 0 for record in self.records)

    @property
    def total_output_tokens(self) -> int:
        return sum(record.output_tokens or 0 for record in self.records)
