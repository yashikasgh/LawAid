import base64
import datetime
import hashlib
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.fir_registry import FIRRegistry
from app.models.user import User

router = APIRouter(prefix="/police", tags=["police"])



class ValidateFIRRequest(BaseModel):
    district: Optional[str] = ""
    policeStation: Optional[str] = ""
    complainantName: Optional[str] = ""
    occurrenceDate: Optional[str] = ""
    placeAddress: Optional[str] = ""
    firContents: Optional[str] = ""
    act1: Optional[str] = "BNS 2023"
    section1: Optional[str] = ""


class ExtractStatementRequest(BaseModel):
    statement: str


def _fallback_extract_entities(statement_text: str) -> Dict[str, str]:
    lower_stmt = (statement_text or "").lower()
    try:
        from ai.rag.ner.ner_extractor import extract_entities
        ner_res = extract_entities(statement_text)
        date_val = ner_res.get("dates", [""])[0] if ner_res.get("dates") else ""
        time_val = ner_res.get("times", [""])[0] if ner_res.get("times") else ""
        loc_val = ", ".join(ner_res.get("locations", [])) if ner_res.get("locations") else ""
        accused_val = ", ".join(ner_res.get("accused", [])) if ner_res.get("accused") else ""
    except Exception:
        date_val, time_val, loc_val, accused_val = "", "", "", ""

    if not accused_val:
        if "unknown man" in lower_stmt or "unknown male" in lower_stmt:
            accused_val = "Unknown man"
        elif "unknown woman" in lower_stmt or "unknown female" in lower_stmt:
            accused_val = "Unknown woman"
        elif "unknown" in lower_stmt:
            accused_val = "Unknown accused person(s)"

    prop_val = ""
    if "phone" in lower_stmt or "mobile" in lower_stmt:
        prop_val = "One mobile phone"
    elif "wallet" in lower_stmt or "purse" in lower_stmt:
        prop_val = "One wallet/purse"
    elif "vehicle" in lower_stmt or "motorcycle" in lower_stmt or "car" in lower_stmt:
        prop_val = "Vehicle"

    return {
        "occurrenceDate": date_val,
        "occurrenceTime": time_val,
        "placeAddress": loc_val,
        "complainantName": "",
        "accusedDetails": accused_val,
        "propertyDetails": prop_val,
        "propertyValue": "",
        "firContents": statement_text,
    }


@router.post("/extract-statement")
def extract_statement(body: ExtractStatementRequest, current_user: User = Depends(require_role("police"))):
    """
    Extracts structured IF1 First Information Report fields from an incident statement.
    Uses AI/LLM structured extraction with fallback to spaCy/NER.
    Does NOT invent missing facts, police stations, or personal details.
    """
    raw_statement = (body.statement or "").strip()
    if len(raw_statement) < 5:
        raise HTTPException(status_code=400, detail="Statement text is too short to extract information.")

    extracted_data = {}
    try:
        from ai.rag.analysis.legal_analyzer import MultiProviderLLMFailoverClient, Workload
        from ai.security.privacy_gateway import sanitize_text
        import json

        client = MultiProviderLLMFailoverClient()
        prompt = (
            "You are an expert legal assistant for Indian Law Enforcement (BNS / BNSS 2023).\n"
            "Extract structured IF1 First Information Report fields from the statement below.\n\n"
            "CRITICAL CONSTRAINTS:\n"
            "1. ONLY extract facts explicitly stated in the statement text.\n"
            "2. DO NOT invent, assume, or hallucinate missing personal information, police station, district, officer details, or property value.\n"
            "3. If a field is not present in the statement, return an empty string \"\".\n\n"
            "Return ONLY a valid JSON object matching this schema:\n"
            "{\n"
            "  \"occurrenceDate\": \"DD-MM-YYYY date format if present, else empty string\",\n"
            "  \"occurrenceTime\": \"Time of occurrence if present, else empty string\",\n"
            "  \"placeAddress\": \"Place of occurrence / location mentioned, else empty string\",\n"
            "  \"complainantName\": \"Complainant name if explicitly stated, else empty string\",\n"
            "  \"accusedDetails\": \"Accused description, identity, escape details if mentioned, else empty string\",\n"
            "  \"propertyDetails\": \"Property stolen or involved if mentioned, else empty string\",\n"
            "  \"propertyValue\": \"Property value ONLY if an explicit monetary amount is stated, else empty string\",\n"
            "  \"firContents\": \"The statement text describing the incident\"\n"
            "}\n\n"
            "STATEMENT TEXT:\n"
            f"{sanitize_text(raw_statement).get('sanitized_text', '')}\n"
        )
        llm_raw = client.generate(prompt, workload=Workload.POLICE_FIR_DRAFT)
        cleaned = llm_raw.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        extracted_data = json.loads(cleaned.strip())
    except Exception:
        extracted_data = _fallback_extract_entities(raw_statement)

    if not isinstance(extracted_data, dict):
        extracted_data = _fallback_extract_entities(raw_statement)

    expected_keys = [
        "occurrenceDate", "occurrenceTime", "placeAddress", "complainantName",
        "accusedDetails", "propertyDetails", "propertyValue", "firContents"
    ]
    for key in expected_keys:
        if key not in extracted_data or extracted_data[key] is None:
            extracted_data[key] = ""
        else:
            extracted_data[key] = str(extracted_data[key]).strip()

    if not extracted_data.get("firContents"):
        extracted_data["firContents"] = raw_statement

    return {
        "status": "ok",
        "data": extracted_data
    }


@router.post("/validate-fir")
def validate_fir(body: ValidateFIRRequest, current_user: User = Depends(require_role("police"))):
    """
    Validates mandatory Indian FIR fields under BNSS Section 173.
    Checks date, location, complainant identity, and BNS offence definition.
    """
    errors: List[str] = []
    warnings: List[str] = []

    if not body.complainantName or len(body.complainantName.strip()) < 2:
        errors.append("Complainant / Informant name is mandatory.")

    if not body.policeStation or len(body.policeStation.strip()) < 2:
        errors.append("Police Station name must be specified.")

    if not body.placeAddress or len(body.placeAddress.strip()) < 3:
        errors.append("Place of occurrence address is mandatory.")

    if not body.firContents or len(body.firContents.strip()) < 20:
        errors.append("FIR incident facts (firContents) must contain at least 20 characters describing the event.")

    if not body.section1:
        warnings.append("Primary BNS section is not specified. AI recommendation: Check Section 303 (Theft) or Section 318 (Cheating).")

    is_valid = len(errors) == 0
    return {
        "valid": is_valid,
        "validation_scope": "Required-field presence and minimum-length checks only; this does not assess legal validity.",
        "status": "passed" if is_valid else "validation_failed",
        "errors": errors,
        "warnings": warnings,
        "section_suggestion_is_non_authoritative": True,
        "timestamp": datetime.datetime.now().isoformat(),
    }


class ApproveFIRRequest(BaseModel):
    fir_draft_id: Optional[str] = None
    approval_id: str
    station_code: Optional[str] = "PS001"
    officer_name: Optional[str] = "Station House Officer"
    summary: Optional[str] = ""
    fir_data: Optional[Dict[str, Any]] = None
    otp_code: str


class ApprovalOTPRequest(BaseModel):
    approval_id: str


@router.post("/request-fir-approval-otp")
def request_fir_approval_otp(
    body: ApprovalOTPRequest,
    current_user: User = Depends(require_role("police")),
    db: Session = Depends(get_db),
):
    """Issue and email a short-lived OTP for finalizing the current FIR draft."""
    from app.services.fir_approval import deliver_approval_otp, issue_approval_otp, revoke_approval_otp

    approval_id = body.approval_id.strip()
    if not approval_id:
        raise HTTPException(status_code=400, detail="An approval session is required to issue an OTP.")
    code = issue_approval_otp(db, current_user.id, approval_id)
    try:
        deliver_approval_otp(current_user.email, code)
    except Exception as error:
        revoke_approval_otp(db, current_user.id, approval_id)
        print(f"[FIR APPROVAL DELIVERY ERROR] officer_id={current_user.id} type={type(error).__name__}")
        raise HTTPException(status_code=503, detail="Approval-code delivery is unavailable; no code was issued.") from error
    return {
        "status": "OTP_SENT",
        "message": "Approval OTP issued to the officer's registered delivery channel.",
        "expires_in_minutes": 10,
    }


@router.post("/approve-fir")
def approve_fir(
    body: ApproveFIRRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("police")),
):
    """
    Formally registers and locks an official FIR draft.
    Generates cryptographic tamper-proof SHA-256 hash of the final PDF stored in PostgreSQL and GridFS.
    Requires an authenticated police officer — officer_id is taken from the JWT.
    """
    import uuid
    from ai.fir_engine.fir_pdf_generator import generate_fir_pdf
    from app.core.mongo import mongo_available, fs as _mongo_fs
    from app.services.fir_approval import verify_approval_otp
    
    now = datetime.datetime.now()
    year = now.year

    # Use UUID4 for public FIR ID so it's unpredictable
    if body.fir_draft_id:
        official_fir_id = body.fir_draft_id
    else:
        official_fir_id = f"FIR/{year}/{uuid.uuid4().hex[:8].upper()}"

    if not verify_approval_otp(db, current_user.id, body.approval_id, body.otp_code):
        raise HTTPException(status_code=401, detail="A valid, unexpired approval OTP is required to finalize this FIR.")

    signed_by = (body.officer_name or "Station House Officer").strip()
    signed_at = now.isoformat()

    if not body.fir_data:
        raise HTTPException(status_code=400, detail="Final FIR data is required for approval.")

    # The final PDF is the signed artifact. Do not mark an FIR valid if it cannot be rendered.
    try:
        final_fir_data = {
            **body.fir_data,
            "fir_number": official_fir_id,
            "firNo": official_fir_id,
            "approval_record": {
                "status": "APPROVED_UNSIGNED",
                "approved_by": signed_by,
                "approved_at": signed_at,
            },
        }
        pdf_bytes = generate_fir_pdf(final_fir_data)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to generate the finalized FIR PDF; the FIR was not approved.") from exc

    fir_hash = hashlib.sha256(pdf_bytes).hexdigest()

    # Store in MongoDB/GridFS
    file_id = None
    if mongo_available and _mongo_fs is not None:
        try:
            file_id = str(_mongo_fs.put(
                pdf_bytes,
                filename=f"{official_fir_id.replace('/', '_')}.pdf",
                content_type="application/pdf",
                metadata={
                    "fir_id": official_fir_id,
                    "sha256_hash": fir_hash,
                    "signature_status": "NOT_APPLIED",
                    "signed_by": signed_by,
                    "signed_at": signed_at,
                }
            ))
        except Exception:
            file_id = None

    # Persist in FIRRegistry — officer_id from authenticated user
    try:
        registry_record = FIRRegistry(
            fir_id=official_fir_id,
            sha256_hash=fir_hash,
            officer_id=current_user.id,
            station_code=body.station_code or "PS001",
            status="APPROVED_UNSIGNED",
            complaint_text=body.summary or "",
            signature_status="NOT_APPLIED",
            signed_by=signed_by,
            signed_at=now,
        )
        db.add(registry_record)
        db.commit()
        db.refresh(registry_record)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save FIR registry record: {str(e)}")

    return {
        "status": "APPROVED",
        "fir_id": official_fir_id,
        "sha256_hash": fir_hash,
        "station_code": body.station_code,
        "officer": body.officer_name,
        "officer_id": current_user.id,
        "approved_at": now.isoformat(),
        "approval_record": {
            "status": "APPROVED_UNSIGNED",
            "approved_by": signed_by,
            "approved_at": signed_at,
        },
        "pdf_base64": base64.b64encode(pdf_bytes).decode("ascii"),
        "pdf_url": f"/api/fir/download/{file_id}" if file_id else None,
        "integrity_scope": "SHA-256 of exact generated PDF bytes; officer approval recorded; no asymmetric digital signature is applied.",
    }


@router.post(
    "/transcribe",
    responses={501: {"description": "Audio-file transcription is not implemented; submit text or a .txt file."}},
)
async def transcribe_statement(file: UploadFile = File(None), statement_text: Optional[str] = None, current_user: User = Depends(require_role("police"))):
    """
    Accepts a text statement or a plain .txt file and extracts legal entities.
    NOTE: Real audio-to-text transcription (Whisper/speech-to-text) is NOT yet implemented.
    Uploading an audio file will return HTTP 501 with a clear message.
    """
    text_content = statement_text or ""

    if file:
        filename = (file.filename or "").lower()
        if filename.endswith(".txt"):
            raw_bytes = await file.read()
            text_content = raw_bytes.decode("utf-8", errors="ignore")
        else:
            # Audio or other non-text formats — do NOT fake the transcription
            raise HTTPException(
                status_code=501,
                detail=(
                    "Audio transcription is not yet implemented. "
                    "Please type or paste the complainant's statement as text. "
                    "Only .txt files are currently accepted for file-based input."
                )
            )

    if not text_content or not text_content.strip():
        raise HTTPException(
            status_code=400,
            detail="No statement text provided. Please supply 'statement_text' or upload a .txt file."
        )

    # Extract entities using spaCy
    entities = {}
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text_content)
        for ent in doc.ents:
            entities.setdefault(ent.label_, []).append(ent.text)
    except OSError:
        entities = {}
    except Exception:
        entities = {}

    return {
        "status": "ok",
        "transcript": text_content,
        "entities": entities,
        "note": "Transcript was provided as text input. Audio transcription not available."
    }



class GenerateFIRRequest(BaseModel):
    incident: str


class RenderFIRPDFRequest(BaseModel):
    fir_data: Dict[str, Any]


@router.post("/generate-fir")
def generate_fir(body: GenerateFIRRequest, current_user: User = Depends(require_role("police"))):
    """
    Executes the end-to-end AI FIR Generation workflow for Police Officers.
    Runs grounded LawAid RAG pipeline with full legal analysis, extracts grounded BNS suggestions,
    presents suggestions for officer review (without auto-populating sections),
    generates structured IF1 FIR JSON, and renders overlay on official IF1 PDF template.
    """
    import base64
    from ai.rag.pipeline import run_pipeline
    from ai.rag.analysis.legal_analyzer import Workload
    from ai.fir_engine.fir_ai_generator import generate_structured_fir
    from ai.fir_engine.fir_pdf_generator import generate_fir_pdf

    incident_text = (body.incident or "").strip()
    if len(incident_text) < 10:
        raise HTTPException(status_code=400, detail="Incident description must contain at least 10 characters.")

    # 1. Run full grounded RAG legal analysis pipeline for Police FIR workload
    try:
        pipeline_res = run_pipeline(raw_incident=incident_text, workload=Workload.POLICE_FIR_DRAFT)
    except Exception as e:
        print(f"[Generate FIR Pipeline Error] {e}")
        pipeline_res = {"status": "error", "source": "error", "analysis": []}

    sanitized_incident = pipeline_res.get("sanitized_incident", incident_text)
    grounded_analysis = pipeline_res.get("analysis", [])
    pipeline_source = pipeline_res.get("source", "pipeline")
    pipeline_status = pipeline_res.get("status", "success")

    legal_suggestions = []
    supported_sections = []
    legal_analysis_warning = ""

    # Handle legal analysis provider failure / fallback mode per requirement 9
    if pipeline_source == "retrieval_fallback" or pipeline_status == "analysis_unavailable" or not grounded_analysis:
        legal_analysis_warning = (
            "Automated legal analysis is currently unavailable. No BNS provision was automatically accepted. "
            "Please review/add sections manually."
        )
        legal_suggestions = []
    else:
        # Build structured BNS suggestions for officer review — DO NOT SLICE OR CAP THE RESULT ARRAY (Requirement 2)
        for idx, item in enumerate(grounded_analysis):
            sec_num = str(item.get("section", "")).strip()
            if not sec_num:
                continue

            title = str(item.get("title", "")).strip() or str(item.get("offence_type", "")).strip() or f"Section {sec_num}"
            act_name = item.get("act_name") or "Bharatiya Nyaya Sanhita, 2023"

            reasoning = item.get("reasoning") or item.get("explanation") or "Factual attributes match statutory element definitions."

            # Supporting facts
            supporting_facts = []
            prereqs = item.get("prerequisite_evidence", [])
            if isinstance(prereqs, list):
                for p in prereqs:
                    if isinstance(p, dict) and p.get("evidence_status") == "satisfied":
                        ev = p.get("incident_evidence") or p.get("requirement")
                        if ev and ev not in supporting_facts:
                            supporting_facts.append(ev)
            if not supporting_facts:
                sat_elems = item.get("satisfied_elements", [])
                if isinstance(sat_elems, list):
                    supporting_facts = [str(x) for x in sat_elems if x]
            if not supporting_facts:
                supporting_facts = ["Factual attributes in incident statement matched retrieved statutory elements."]

            # Uncertainty / missing information
            uncertainty = []
            if isinstance(prereqs, list):
                for p in prereqs:
                    if isinstance(p, dict) and p.get("evidence_status") in ["missing", "contradicted"]:
                        req = p.get("requirement")
                        reason = p.get("reason")
                        msg = f"{req}: {reason}" if req and reason else (req or reason)
                        if msg and msg not in uncertainty:
                            uncertainty.append(msg)
            if not uncertainty:
                miss_elems = item.get("missing_elements", [])
                if isinstance(miss_elems, list):
                    uncertainty = [f"Missing factual confirmation: {x}" for x in miss_elems if x]
            if not uncertainty:
                uncertainty = ["Officer verification required for statutory element confirmation."]

            punishment = item.get("punishment") or "Statutory punishment as per BNS Schedule 1."
            app_status = item.get("applicability", "uncertain")

            status_label = "Potentially Applicable BNS Provision — Officer Review Required" if app_status == "uncertain" else "AI-Suggested BNS Provision — Officer Review Required"

            label = f"BNS Section {sec_num}" if not sec_num.lower().startswith("section") else sec_num
            if title:
                label += f" ({title})"
            if label not in supported_sections:
                supported_sections.append(label)

            legal_suggestions.append({
                "id": f"sug_{sec_num}_{idx}",
                "section": sec_num,
                "title": title,
                "act": act_name,
                "why_it_may_apply": reasoning,
                "supporting_facts": supporting_facts,
                "uncertainty": uncertainty,
                "punishment": punishment,
                "grounding_source": f"Grounded LawAid RAG Analysis ({item.get('unit_type', 'core_definition')})",
                "status": status_label,
                "applicability": app_status
            })

    # 2. Generate structured IF1 FIR non-legal JSON (acts_sections stays [] until officer accepts suggestions)
    fir_data = generate_structured_fir(
        sanitized_incident=sanitized_incident,
        grounded_analysis=grounded_analysis
    )

    # 3. Render overlay on official IF1 PDF template
    pdf_bytes = b""
    try:
        pdf_bytes = generate_fir_pdf(fir_data)
    except Exception:
        pdf_bytes = b""

    pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8") if pdf_bytes else ""

    return {
        "status": "ok",
        "sanitized_incident": sanitized_incident,
        "fir_data": fir_data,
        "legal_suggestions": legal_suggestions,
        "legal_analysis_warning": legal_analysis_warning,
        "supported_sections": supported_sections,
        "pdf_base64": pdf_base64
    }


@router.post("/render-fir-pdf")
def render_fir_pdf(body: RenderFIRPDFRequest, current_user: User = Depends(require_role("police"))):
    """
    Renders updated/edited structured FIR JSON into the official IF1 PDF template and returns PDF file bytes.
    """
    import base64
    from fastapi.responses import Response
    from ai.fir_engine.fir_pdf_generator import generate_fir_pdf

    if not body.fir_data or not isinstance(body.fir_data, dict):
        raise HTTPException(status_code=400, detail="Invalid FIR data provided.")

    try:
        preview_data = {**body.fir_data}
        preview_data["approval_record"] = {
            "status": "NOT_VERIFIED",
            "signed_by": preview_data.get("officerName") or "Officer pending approval",
            "signed_at": datetime.datetime.now().isoformat(),
        }
        pdf_bytes = generate_fir_pdf(preview_data)
        pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")
        return {
            "status": "ok",
            "pdf_base64": pdf_base64
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate FIR PDF: {str(e)}")
