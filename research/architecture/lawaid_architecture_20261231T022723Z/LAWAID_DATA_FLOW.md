# LawAid functional data flow

## Citizen

1. frontend/app/citizen/complaint/page.tsx submits text to bnsAPI.analyze and
   can save a complaint through /api/complaints.
2. /fir/analyze calls run_pipeline. The pipeline invokes a preprocessing
   gateway before entity extraction and query formation. The effectiveness
   of privacy protection is unverified.
3. Retrieval queries the BNS collection, optionally groups results by section,
   and passes selected context to legal analysis. A configured skip path
   returns deterministic candidate-based output.
4. /fir/understand is a separate uploaded-document path. /fir/saved stores
   analysis records and can associate file bytes with GridFS.

## Police

1. The drafting page collects an incident statement and calls generateFir.
2. /police/generate-fir invokes the pipeline and structured FIR generation.
   The UI supports editing and draft saving. The preview page reads the
   browser draft and produces a PDF preview.
3. /police/render-fir-pdf invokes the server PDF renderer and returns bytes.
   The separate /fir/generate path stores a generated PDF in GridFS.
4. Officer review is represented in the editing and preview workflow.
   The approval-control path was not assessed. A rendered preview alone
   does not establish final approval.

## Lawyer

1. The documents page requests a workspace and submits files to the
   /lawyer/cases/{case_id}/documents endpoint.
2. The handler stores bytes in GridFS and metadata in SQLAlchemy models.
   A background task parses PDF, DOCX or image content and writes results
   and status to the document row.
3. The analysis endpoint calls extract_case_information. The UI can edit
   analysis and timeline records. The export endpoint builds a PDF stream.

These are source-level paths, not observed end-to-end executions.
See the component inventory for file and line references.
