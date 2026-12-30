from ai.rag.ner import ner_extractor


def test_entity_extraction_has_explicit_deterministic_fallback(monkeypatch):
    monkeypatch.setattr(ner_extractor, "_NLP", None)
    result = ner_extractor.extract_entities("On 5 September 2026, a person stole a phone.")
    assert result["offence_types"] == ["theft"]
    assert result["dates"] == ["5 September 2026"]
    assert result["raw_text"].endswith("stole a phone.")
