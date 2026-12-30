from types import SimpleNamespace
from unittest.mock import patch

from app.routers.police import ExtractStatementRequest, extract_statement


def test_police_statement_is_sanitized_before_provider_prompt():
    raw_email = "citizen@example.com"
    raw_phone = "9876543210"
    observed = {}

    class FakeClient:
        def generate(self, prompt, workload=None):
            observed["prompt"] = prompt
            return '{"occurrenceDate":"","occurrenceTime":"","placeAddress":"","complainantName":"","accusedDetails":"","propertyDetails":"","propertyValue":"","firContents":""}'

    user = SimpleNamespace(id=10, role="police")
    with patch("ai.rag.analysis.legal_analyzer.MultiProviderLLMFailoverClient", return_value=FakeClient()):
        extract_statement(
            ExtractStatementRequest(statement=f"Theft reported by {raw_email}, call {raw_phone}."),
            current_user=user,
        )

    assert "EMAIL_1" in observed["prompt"]
    assert "PHONE_1" in observed["prompt"]
    assert raw_email not in observed["prompt"]
    assert raw_phone not in observed["prompt"]
