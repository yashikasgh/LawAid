import pytest

from ai.security import privacy_gateway


class Entity:
    label_ = "PERSON"

    def __init__(self, text, start, end):
        self.text, self.start_char, self.end_char = text, start, end


class FakeNLP:
    def __init__(self, spans):
        self.spans = spans

    def __call__(self, text):
        class Doc:
            pass
        doc = Doc()
        doc.ents = [Entity(text[start:end], start, end) for start, end in self.spans]
        return doc


@pytest.mark.parametrize("text,name", [
    ("Asha Mehta reported a theft.", "Asha Mehta"),
    ("रोहित शर्मा ने चोरी की सूचना दी।", "रोहित शर्मा"),
    ("Victim R0h1t Sharma reported theft.", "R0h1t Sharma"),
])
def test_name_ner_redacts_english_hindi_and_ocr_noisy_spans(monkeypatch, text, name):
    start = text.index(name)
    monkeypatch.setattr(privacy_gateway, "_load_name_ner", lambda: FakeNLP([(start, start + len(name))]))
    result = privacy_gateway.sanitize_text(text, ner_mode="required")
    assert name not in result["sanitized_text"]
    assert result["name_ner_status"] == "active"
    assert result["identifier_scrubbing"] == "deterministic_regex"
    assert result["replacement_map"]["PERSON_NAME_1"] == "person_name"


def test_ner_name_and_regex_identifiers_are_both_scrubbed(monkeypatch):
    text = "Asha Mehta can be reached at 9876543210."
    start = text.index("Asha Mehta")
    monkeypatch.setattr(privacy_gateway, "_load_name_ner", lambda: FakeNLP([(start, start + len("Asha Mehta"))]))
    result = privacy_gateway.sanitize_text(text, ner_mode="required")
    assert "Asha Mehta" not in result["sanitized_text"]
    assert "9876543210" not in result["sanitized_text"]
    assert {item["category"] for item in result["detections"]} == {"person_name", "phone"}


def test_required_ner_fails_closed_when_model_missing(monkeypatch):
    monkeypatch.setattr(privacy_gateway, "_load_name_ner", lambda: None)
    with pytest.raises(RuntimeError, match="required but unavailable"):
        privacy_gateway.sanitize_text("Asha reported theft", ner_mode="required")


def test_auto_mode_marks_name_detection_unavailable(monkeypatch):
    monkeypatch.setattr(privacy_gateway, "_load_name_ner", lambda: None)
    result = privacy_gateway.sanitize_text("Asha reported theft", ner_mode="auto")
    assert result["sanitized_text"] == "Asha reported theft"
    assert result["name_ner_status"] == "unavailable"
