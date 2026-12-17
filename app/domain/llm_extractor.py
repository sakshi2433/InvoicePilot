import json

from pydantic import ValidationError

from app.domain.extractor import InvoiceExtractionError
from app.domain.invoice import Invoice
from app.llm.protocol import LLMProvider
from app.llm.types import LLMRequest, Message

SYSTEM_PROMPT = """
You are an invoice data extraction system.

Extract the invoice information from the supplied text.
Return exactly one valid JSON object and nothing else.
Do not include Markdown fences or explanatory text.

The JSON object must contain:
- vendor_name
- invoice_number
- issue_date (YYYY-MM-DD)
- due_date (YYYY-MM-DD)
- currency (USD, EUR, or INR)
- lines: an array containing description, quantity, unit_price, and tax_rate
- stated_total

Represent monetary values, quantities, and tax rates as JSON numbers.
Represent tax_rate as a decimal fraction (for example, 0.18 for 18%).
Do not invent missing values. If required information is missing or unclear,
return an empty JSON object.
"""


class LLMInvoiceExtractor:
    """Extract and validate invoice data from text using an LLM."""

    def __init__(self, llm: LLMProvider, model: str) -> None:
        self.llm = llm
        self.model = model

    async def extract(self, content: str) -> Invoice:
        """Extract an invoice from text and validate the structured result."""
        if not content.strip():
            raise InvoiceExtractionError("Invoice text cannot be empty.")

        request = LLMRequest(
            model=self.model,
            messages=[
                Message(role="system", content=SYSTEM_PROMPT),
                Message(
                    role="user",
                    content=f"Extract the invoice from this text:\n\n{content}",
                ),
            ],
            temperature=0.0,
        )

        try:
            response = await self.llm.complete(request)
        except Exception as exc:
            raise InvoiceExtractionError("LLM invoice extraction failed.") from exc

        try:
            data = json.loads(response.content)
        except json.JSONDecodeError as exc:
            raise InvoiceExtractionError("LLM returned invalid JSON.") from exc

        try:
            return Invoice.model_validate(data)
        except ValidationError as exc:
            raise InvoiceExtractionError("LLM output does not contain a valid invoice.") from exc
