"""privacy_gateway.py — Identifier regex scrubbing with optional probabilistic name NER.

Located at: ai/security/privacy_gateway.py
"""

import re
import os
from functools import lru_cache
from typing import Dict, List, Any, Optional, Tuple


# Regex patterns for sensitive identifiers
EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
PAN_PATTERN = re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b')
AADHAAR_PATTERN = re.compile(r'\b[2-9]\d{3}[\-\s]?\d{4}[\-\s]?\d{4}\b')
PHONE_PATTERN = re.compile(r'(?:\+?91[\-\s]?)?(?:0)?\b[6-9](?:[\-\s]?\d){9}\b')
_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
NER_MODEL_NAME = os.getenv("LAWAID_PRIVACY_NER_MODEL", "en_core_web_sm")


@lru_cache(maxsize=1)
def _load_name_ner():
    try:
        import spacy
        return spacy.load(NER_MODEL_NAME)
    except (ImportError, OSError):
        return None


def _ner_mode(requested: Optional[str]) -> str:
    mode = (requested or os.getenv("LAWAID_PRIVACY_NER_MODE", "auto")).strip().lower()
    if mode not in {"off", "auto", "required"}:
        raise ValueError("NER mode must be off, auto, or required")
    return mode


def _person_name_matches(text: str, mode: str) -> Tuple[List[Tuple[int, int, str]], str]:
    if mode == "off":
        return [], "disabled"
    nlp = _load_name_ner()
    if nlp is None:
        if mode == "required":
            raise RuntimeError(f"Privacy name NER model '{NER_MODEL_NAME}' is required but unavailable")
        return [], "unavailable"
    found = []
    try:
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ in {"PERSON", "VICTIM", "ACCUSED"} and ent.text.strip():
                found.append((ent.start_char, ent.end_char, ent.text))
    except Exception as exc:
        if mode == "required":
            raise RuntimeError("Privacy name NER failed") from exc
        return [], "error"
    return found, "active"


def _pattern_matches(pattern: re.Pattern, text: str):
    """Match ASCII-shaped identifiers while preserving one-to-one source spans."""
    normalized = text.translate(_DEVANAGARI_DIGITS)
    return [(match.start(), match.end(), text[match.start():match.end()]) for match in pattern.finditer(normalized)]


def detect_sensitive_data(text: str) -> List[Dict[str, Any]]:
    """
    Detect sensitive data occurrences in text using deterministic patterns.

    Returns list of metadata dicts (category, start, end) WITHOUT exposing raw PII text.
    """
    if not text or not isinstance(text, str):
        return []

    matches: List[Tuple[int, int, str]] = []

    # 1. Email matches
    for start, end, _ in _pattern_matches(EMAIL_PATTERN, text):
        matches.append((start, end, "email"))

    # 2. PAN matches
    for start, end, _ in _pattern_matches(PAN_PATTERN, text):
        matches.append((start, end, "pan"))

    # 3. Aadhaar matches
    for start, end, _ in _pattern_matches(AADHAAR_PATTERN, text):
        # Ensure not overlapping with existing match
        if not any(existing_start <= start < existing_end or existing_start < end <= existing_end for existing_start, existing_end, _ in matches):
            matches.append((start, end, "aadhaar"))

    # 4. Phone matches
    for start, end, _ in _pattern_matches(PHONE_PATTERN, text):
        # Ensure not overlapping with existing match
        if not any(existing_start <= start < existing_end or existing_start < end <= existing_end for existing_start, existing_end, _ in matches):
            matches.append((start, end, "phone"))

    # Sort matches by start position
    matches.sort(key=lambda x: x[0])

    detections = []
    for start, end, cat in matches:
        detections.append({
            "category": cat,
            "start": start,
            "end": end
        })

    return detections


def sanitize_text(text: str, ner_mode: Optional[str] = None) -> Dict[str, Any]:
    """
    Scrubs common identifiers using deterministic local regexes and, when enabled,
    person-name spans using the configured spaCy NER model.

    Replaces detected sensitive values with consistent placeholders (e.g., EMAIL_1, PHONE_1).
    Identifier matches are replaced deterministically. Name detection is probabilistic,
    model-dependent, and can miss names; callers can select required mode to fail closed
    when the configured model is unavailable.

    Args:
        text (str): Input text string.

    Returns:
        dict:
            - sanitized_text (str): Text with sensitive identifiers replaced.
            - detections (list): List of category, placeholder, and match counts.
            - replacement_map (dict): Mapping of placeholder name -> category type metadata.
    """
    if not text or not isinstance(text, str):
        return {
            "sanitized_text": "" if text is None else str(text),
            "detections": [],
            "replacement_map": {},
            "identifier_scrubbing": "deterministic_regex",
            "name_ner_status": "not_run",
        }

    selected_ner_mode = _ner_mode(ner_mode)
    # Find raw matches ordered by position. Identifier matches are deterministic;
    # person-name spans are probabilistic and are reported separately.
    raw_matches: List[Tuple[int, int, str, str]] = []  # (start, end, category, raw_val)

    for start, end, raw in _pattern_matches(EMAIL_PATTERN, text):
        raw_matches.append((start, end, "email", raw))

    for start, end, raw in _pattern_matches(PAN_PATTERN, text):
        raw_matches.append((start, end, "pan", raw))

    for start, end, raw in _pattern_matches(AADHAAR_PATTERN, text):
        if not any(s <= start < e or s < end <= e for s, e, _, _ in raw_matches):
            raw_matches.append((start, end, "aadhaar", raw))

    for start, end, raw in _pattern_matches(PHONE_PATTERN, text):
        if not any(s <= start < e or s < end <= e for s, e, _, _ in raw_matches):
            raw_matches.append((start, end, "phone", raw))

    person_matches, name_ner_status = _person_name_matches(text, selected_ner_mode)
    for start, end, raw in person_matches:
        if not any(s < end and start < e for s, e, _, _ in raw_matches):
            raw_matches.append((start, end, "person_name", raw))

    if not raw_matches:
        return {
            "sanitized_text": text,
            "detections": [],
            "replacement_map": {},
            "identifier_scrubbing": "deterministic_regex",
            "name_ner_status": name_ner_status,
        }

    # Sort matches by start position
    raw_matches.sort(key=lambda x: x[0])

    # Assign stable placeholders to unique sensitive strings.
    category_counters: Dict[str, int] = {}
    val_to_placeholder: Dict[Tuple[str, str], Tuple[str, str]] = {}
    placeholder_to_category: Dict[str, str] = {}
    placeholder_counts: Dict[str, int] = {}

    for _, _, category, raw_val in raw_matches:
        key = (category, raw_val.casefold() if category == "person_name" else raw_val)
        if key not in val_to_placeholder:
            count = category_counters.get(category, 0) + 1
            category_counters[category] = count
            placeholder = f"{category.upper()}_{count}"
            val_to_placeholder[key] = (raw_val, placeholder)
            placeholder_to_category[placeholder] = category
            placeholder_counts[placeholder] = 1
        else:
            _, placeholder = val_to_placeholder[key]
            placeholder_counts[placeholder] += 1

    # Replace by source spans to avoid substring collisions and preserve OCR text.
    sanitized = text
    for start, end, category, raw_val in sorted(raw_matches, key=lambda item: item[0], reverse=True):
        key = (category, raw_val.casefold() if category == "person_name" else raw_val)
        sanitized = sanitized[:start] + val_to_placeholder[key][1] + sanitized[end:]

    detections_summary = []
    for placeholder, category in placeholder_to_category.items():
        detections_summary.append({
            "category": category,
            "placeholder": placeholder,
            "count": placeholder_counts[placeholder]
        })

    return {
        "sanitized_text": sanitized,
        "detections": detections_summary,
        "replacement_map": placeholder_to_category,
        "identifier_scrubbing": "deterministic_regex",
        "name_ner_status": name_ner_status,
    }
