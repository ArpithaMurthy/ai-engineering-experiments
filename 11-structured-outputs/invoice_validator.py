"""Deck 11 demo: valid JSON syntax != valid business logic.
Install: pip install pydantic
Run: python 11-structured-outputs/invoice_validator.py
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field, ValidationError, model_validator


class LineItem(BaseModel):
    description: str
    amount: float = Field(gt=0)


class Invoice(BaseModel):
    vendor: str
    currency: Literal["USD", "EUR", "GBP"]
    po_number: Optional[str] = Field(default=None, description="null if not printed")
    items: list[LineItem]
    total: float = Field(gt=0)

    @model_validator(mode="after")
    def check_total_matches_items(self):
        subtotal = round(sum(i.amount for i in self.items), 2)
        if abs(subtotal - self.total) > 0.01:
            raise ValueError(f"Line items sum to {subtotal}, but total is {self.total}")
        return self


def validate_with_repair(raw_json: str, max_retries: int = 2):
    for attempt in range(max_retries + 1):
        try:
            inv = Invoice.model_validate_json(raw_json)
            print(f"Attempt {attempt}: VALID -> {inv.vendor} {inv.currency} {inv.total}")
            return inv
        except ValidationError as exc:
            print(f"Attempt {attempt}: REJECTED -> {exc.errors()[0]['msg']}")
            if attempt == max_retries:
                raise
            raw_json = '{"vendor":"Acme","currency":"USD","po_number":null,"items":[{"description":"Hosting","amount":100}],"total":100}'


if __name__ == "__main__":
    bad_math = '{"vendor":"Acme","currency":"USD","po_number":null,"items":[{"description":"Hosting","amount":100}],"total":130}'
    validate_with_repair(bad_math)
