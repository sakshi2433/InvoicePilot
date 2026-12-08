from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
    model_validator,
)


class Currency(StrEnum):
    USD = "USD"
    EUR = "EUR"
    INR = "INR"


class InvoiceLine(BaseModel):
    model_config = ConfigDict(frozen=True)

    description: str = Field(min_length=1)
    quantity: Decimal = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=1)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total(self) -> Decimal:
        gross = self.quantity * self.unit_price * (1 + self.tax_rate)
        return gross.quantize(Decimal("0.01"))


class Invoice(BaseModel):
    vendor_name: str = Field(min_length=1)
    invoice_number: str
    issue_date: date
    due_date: date
    currency: Currency
    lines: list[InvoiceLine] = Field(min_length=1)
    stated_total: Decimal = Field(ge=0)

    @field_validator("invoice_number")
    @classmethod
    def normalise_number(cls, v: str) -> str:
        v = v.strip().upper()
        if not v:
            raise ValueError("invoice_number cannot be blank")
        return v

    @model_validator(mode="after")
    def check_consistency(self) -> Self:
        if self.due_date < self.issue_date:
            raise ValueError("due_date is before issue_date")

        computed = sum(
            (line.total for line in self.lines),
            Decimal("0"),
        )

        if abs(computed - self.stated_total) > Decimal("0.02"):
            raise ValueError(f"stated_total {self.stated_total} != computed {computed}")

        return self
