"""Live strict JSON Schema parsing + Pydantic cross-field validation.
Works with OpenAI, Gemini OpenAI-compatible API, or Ollama (>= 0.5).
Install: pip install -r requirements.txt
Run: python 11-structured-outputs/live_structured_parse.py
"""

import os
from typing import Literal, Optional
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError, model_validator

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("LLM_API_KEY", "ollama"),
)
MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")


class LineItem(BaseModel):
    description: str
    amount: float = Field(gt=0)


class Invoice(BaseModel):
    vendor: str
    currency: Literal["USD", "EUR", "GBP"]
    po_number: Optional[str] = Field(default=None, description="null if missing from receipt")
    items: list[LineItem]
    total: float = Field(gt=0)

    @model_validator(mode="after")
    def verify_math(self):
        subtotal = round(sum(i.amount for i in self.items), 2)
        if abs(subtotal - self.total) > 0.01:
            raise ValueError(f"Items sum to {subtotal}, but total says {self.total}")
        return self


RAW_RECEIPT = "Vendor: CloudHost Inc. Currency: USD. Items: Hosting $100, Support $25. Total printed: $125. No PO number."

try:
    completion = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": "Extract the invoice faithfully. Use null for missing fields."},
            {"role": "user", "content": RAW_RECEIPT},
        ],
        response_format=Invoice,
    )
    invoice = completion.choices[0].message.parsed
    print("PARSED & VALIDATED:", invoice.model_dump_json(indent=2))
except ValidationError as exc:
    print("SCHEMA OK, BUSINESS RULE FAILED:", exc.errors()[0]["msg"])
