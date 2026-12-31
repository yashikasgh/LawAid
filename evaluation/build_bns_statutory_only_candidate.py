"""Build a separate, unembedded BNS statutory-text candidate.

This script reads (never edits) the local processed BNS source and the official
Gazette PDF. Automated comparisons are deliberately labelled as screening, not
legal verification. Rows with unresolved body-token differences are excluded.
Run with the project AI virtualenv because it supplies PyMuPDF.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "ai/rag/data/processed/bns_sections.json"
GAZETTE = ROOT / "research/sources/official/bns_act_45_of_2023_original_gazette.pdf"
INDIA_CODE = ROOT / "research/sources/official/india_code_bns_as_on_2025-10-06.pdf"
RECON = ROOT / "research/BNS_STEP2F_COMPLETE_SECTION_RECONCILIATION.csv"
DEFAULT_OUT = ROOT / "evaluation/data/bns_statutory_only_candidate/bns_statutory_only_candidate.jsonl"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def local_body(record: dict) -> str:
    text = str(record["text"])
    match = re.match(r"^\s*" + re.escape(str(record["number"])) + r"\.", text)
    rest = text[match.end():] if match else text
    marks = list(re.finditer(r"[\ufffd\u2014\u2013]+", rest))
    if not marks:
        raise ValueError(f"Section {record['number']}: no heading/body separator")
    use = 1 if rest.lstrip().startswith(("\ufffd", "\u2014", "\u2013")) and len(marks) > 1 else 0
    end = marks[use].end()
    while end < len(rest) and rest[end] in "\ufffd\u2014\u2013":
        end += 1
    body = rest[end:].strip()
    body = re.split(r"(?im)^\s*STATEMENT OF OBJECTS AND REASONS\s*$", body)[0].strip()
    # In the Gazette this Act number is in the right-hand marginal note, not
    # in the provision body. Preserve it as separate metadata below.
    if int(record["number"]) == 358:
        body = re.sub(r"\s*\(45 of 1860\)", "", body, count=1)
    return body


def normalized(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold().replace("\ufffd", "-")
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    text = text.replace("’", "'")
    text = re.sub(r"(?<=[a-z])-\s+(?=[a-z])", "", text)
    return re.sub(r"\s+", " ", text).strip()


def word_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalized(text).replace("-", " "))


def gazette_sections() -> tuple[dict[int, str], dict[int, int]]:
    doc = fitz.open(GAZETTE)
    sections: dict[int, list[str]] = {}
    pages: dict[int, int] = {}
    active: int | None = None
    for page_no, page in enumerate(doc, start=1):
        blocks = sorted(page.get_text("blocks"), key=lambda b: (b[1], b[0]))
        for block in blocks:
            x0, y0, x1, _y1, text, *_ = block
            # Gazette main provision column; marginal notes are separately
            # checked below and must not be folded into body text.
            if x0 < 108 or x1 > 485 or y0 < 80 or y0 > 760:
                continue
            for line in text.splitlines():
                if active == 358 and re.search(r"DIWAKAR SINGH|UPLOADED BY THE MANAGER", line, re.I):
                    active = None
                start = re.match(r"^\s*(\d{1,3})\.\s*", line)
                if start and 1 <= int(start.group(1)) <= 358:
                    active = int(start.group(1))
                    pages.setdefault(active, page_no)
                    sections.setdefault(active, [])
                if active is not None:
                    sections[active].append(line)
    doc.close()
    if set(sections) != set(range(1, 359)):
        raise ValueError("Gazette section-anchor scan did not find exactly 1..358")
    result: dict[int, str] = {}
    for number, lines in sections.items():
        cleaned: list[str] = []
        skip_chapter_title = False
        for line in lines:
            if re.match(r"^\s*CHAPTER\s+[IVXLCDM]+\s*$", line, re.I):
                skip_chapter_title = True
                continue
            # Section 315 is followed by this centered italic subheading for
            # section 316; it is not part of section 315's statutory body.
            if line.strip() == "Of criminal breach of trust":
                continue
            if skip_chapter_title:
                if line.strip().isupper() and len(line.strip()) < 100:
                    continue
                skip_chapter_title = False
            cleaned.append(line)
        body = " ".join(cleaned)
        body = re.sub(r"^\s*" + str(number) + r"\.\s*", "", body, count=1)
        if number == 358:
            body = re.split(r"DIWAKAR SINGH|UPLOADED BY THE MANAGER", body, maxsplit=1, flags=re.I)[0]
        result[number] = body.strip()
    return result, pages


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    out = args.output if args.output.is_absolute() else (ROOT / args.output)
    records = json.loads(LOCAL.read_text(encoding="utf-8"))
    rec_rows = {int(row["section_number"]): row for row in csv.DictReader(RECON.open(encoding="utf-8-sig"))}
    gazette, gazette_pages = gazette_sections()
    if len(records) != 358 or set(int(r["number"]) for r in records) != set(range(1, 359)):
        raise ValueError("Local corpus is not exactly sections 1..358")

    output: list[dict] = []
    excluded: list[int] = []
    for source in records:
        n = int(source["number"])
        body = local_body(source)
        gbody = gazette[n]
        # Parent Act identifiers printed in Gazette marginal columns are
        # editorial locators. The known section-358 locator is stored apart.
        if n == 358:
            gbody = re.sub(r"\s*45 of 1860\.?", "", gbody, count=1)
        automated_match = word_tokens(body) == word_tokens(gbody)
        # These cases were independently resolved by direct visual comparison
        # of the cited Gazette and India Code pages. Section 358 also has a
        # separately identified Gazette marginal Act citation, so a naive
        # main-column token comparison is not the right comparison.
        visual_match = n in {146, 358}
        if not automated_match and not visual_match:
            excluded.append(n)
            continue
        markers = []
        for match in re.finditer(r"(?m)^\s*\((\d+|[a-z])\)", body):
            markers.append({"marker": f"({match.group(1)})", "character_offset": match.start()})
        ind_page = rec_rows[n].get("india_code_pdf_page", "")
        title_status = "AUTOMATED_MARGINAL_TITLE_MATCH"
        if n in {174, 175, 315}:
            title_status = "VISUALLY_CHECKED_MARGINAL_TITLE_AND_BODY_PAGE"
        if n == 146:
            title_status = "VISUALLY_CHECKED_SECTION_TITLE_AND_BODY"
        if n == 358:
            title_status = "VISUALLY_CHECKED_SECTION_TITLE_BODY_AND_TRAILING_MATERIAL"
        record = {
            "id": f"bns_{n}",
            "section_number": n,
            "section_title": source["title"],
            "chapter": source["chapter"],
            "statutory_body_text": body,
            "subsection_clause_markers_observed": markers,
            "source_document_id": "BNS_ACT_45_2023_GAZETTE_AND_INDIA_CODE_2025_10_06",
            "source_edition": "BNS Act 45 of 2023; India Code consolidated copy labelled as on 2025-10-06",
            "source_checksums": {
                "original_gazette_sha256": sha256(GAZETTE),
                "india_code_2025_sha256": sha256(INDIA_CODE),
                "local_parser_input_sha256": sha256(LOCAL),
            },
            "page_locator": {
                "original_gazette_pdf_page": gazette_pages[n],
                "india_code_pdf_page": int(ind_page) if str(ind_page).isdigit() else None,
                "india_code_locator_note": "Section 358 continues to page 111; following Statement of Objects and Reasons begins on page 112.",
            },
            "comparison_status": (
                "VISUAL_SOURCE_BODY_MATCH_NOT_LEGAL_REVIEW" if visual_match
                else "AUTOMATED_GAZETTE_BODY_TOKEN_MATCH_NOT_LEGAL_VERIFICATION"
            ),
            "heading_review_status": title_status,
            "separate_marginal_note": ["45 of 1860."] if n == 358 else [],
            "metadata_reference": None,
        }
        output.append(record)
    if len(output) + len(excluded) != 358:
        raise AssertionError("Candidate plus exclusions must account for 358 sections")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in output), encoding="utf-8")
    print(json.dumps({"output": str(out), "records": len(output), "unresolved_excluded_section_numbers": excluded, "sha256": sha256(out)}, indent=2))


if __name__ == "__main__":
    main()
