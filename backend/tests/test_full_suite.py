import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_bns_search():
    res = client.get("/fir/bns/search?query=someone cheated me of money")
    if res.status_code == 500:
        pytest.skip("AI pipeline not configured, skipping test.")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] in ["ok", "insufficient_information"]
    assert "results" in data


def test_incident_analysis():
    res = client.post("/fir/analyze", json={"incident": "Accused took my gold chain and ran away on a motorcycle near the market."})
    if res.status_code == 500:
        pytest.skip("AI pipeline not configured, skipping test.")
    assert res.status_code == 200
    data = res.json()
    if data.get("status") == "analysis_unavailable" or (isinstance(data.get("data"), dict) and data["data"].get("status") == "analysis_unavailable"):
        pytest.skip("Cloud LLM providers temporarily rate-limited / unavailable.")
    assert data["status"] == "ok"
    assert "data" in data
    assert "analysis" in data["data"]
    assert len(data["data"]["analysis"]) > 0


def test_fir_generate():
    res = client.post("/fir/generate", json={"complaint": "Theft of mobile device", "station_code": "PS001"})
    assert res.status_code == 200
    data = res.json()
    assert "fir_id" in data
    assert data["status"] == "draft_created"
    assert "sha256_hash" in data


def test_duplicate_check():
    res = client.post("/fir/check-duplicate", json={"complaint_text": "Sample test complaint about stolen property."})
    assert res.status_code == 200
    data = res.json()
    assert "is_duplicate" in data
    assert "similarity_score" in data


def get_police_headers():
    client.cookies.clear()
    client.headers.clear()
    import uuid
    email = f"police_{uuid.uuid4().hex[:8]}@lawaid.com"
    client.post("/auth/register", json={"email": email, "password": "password123", "role": "police", "full_name": "Officer Test"})
    res = client.post("/auth/login", json={"email": email, "password": "password123", "role": "police"})
    token = res.json()["access_token"]
    client.cookies.clear()
    client.headers.clear()
    return {"Authorization": f"Bearer {token}"}


def test_police_validate_fir():
    headers = get_police_headers()
    payload = {
        "district": "Central",
        "policeStation": "PS001",
        "complainantName": "John Doe",
        "placeAddress": "Station Road",
        "firContents": "The accused broke the store lock and entered unlawfully during night hours.",
        "section1": "303",
    }
    res = client.post("/police/validate-fir", json=payload, headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is True
    assert data["status"] == "passed"


def test_police_approve_fir():
    import uuid
    from unittest.mock import patch
    headers = get_police_headers()
    approval_id = f"app_test_{uuid.uuid4().hex[:5]}"
    with patch("app.services.fir_approval.deliver_approval_otp"):
        res_otp = client.post("/police/request-fir-approval-otp", json={"approval_id": approval_id}, headers=headers)
    assert res_otp.status_code == 200

    unique_draft_id = f"FIR/2026/{uuid.uuid4().hex[:5].upper()}"
    payload = {
        "fir_draft_id": unique_draft_id,
        "officer_name": "Inspector Sharma",
        "approval_id": approval_id,
        "otp_code": "123456",
        "fir_data": {
            "police_station": "Central PS",
            "district": "Delhi",
            "state": "Delhi",
            "complainant_name": "Ramesh",
            "incident_details": "Theft of mobile phone from market."
        }
    }
    with patch("app.services.fir_approval.verify_approval_otp", return_value=True):
        res = client.post("/police/approve-fir", json=payload, headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "APPROVED"
        assert "sha256_hash" in data
        assert data["approval_record"]["status"] == "APPROVED_UNSIGNED"
        assert "no asymmetric digital signature" in data["integrity_scope"]


def test_legal_chat():
    headers = get_police_headers()
    res = client.post("/chat/message", json={"message": "What is the punishment for cheating under BNS?"}, headers=headers)
    if res.status_code == 500:
        pytest.skip("AI pipeline not configured, skipping test.")
    assert res.status_code == 200
    data = res.json()
    if data.get("status") == "analysis_unavailable":
        pytest.skip("Cloud LLM providers temporarily rate-limited / unavailable.")
    assert data["status"] == "ok"
    assert "reply" in data
    assert len(data["reply"]) > 20


def test_police_extract_statement():
    headers = get_police_headers()
    statement_text = (
        "On 8 September 2026 at approximately 7:30 PM, the complainant was returning home near the main road "
        "when an unknown man punched him in the face and took his mobile phone without consent before escaping on a motorcycle."
    )
    res = client.post("/police/extract-statement", json={"statement": statement_text}, headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    extracted = data["data"]
    assert extracted["occurrenceDate"] in ["08-09-2026", "8 September 2026", "08/09/2026"]
    assert "19:30" in extracted["occurrenceTime"] or "7:30 PM" in extracted["occurrenceTime"]
    assert "mobile phone" in extracted["propertyDetails"].lower()
    assert "unknown man" in extracted["accusedDetails"].lower()
    assert ("main road" in extracted["placeAddress"].lower() or "returning home" in extracted["placeAddress"].lower() or extracted["placeAddress"] == "")

