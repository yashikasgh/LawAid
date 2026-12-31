# LawAid system architecture audit

## Scope and evidence

This is a static functional inspection of the current repository. The component
and API inventories cite source locations. IMPLEMENTED means logic is present
and connected to a source-level path. It does not establish deployment health.
PARTIALLY IMPLEMENTED denotes an incomplete path. UNVERIFIED denotes a claim
not established by this inspection. No component was classified as PLANNED
solely from documentation.

Security-focused analysis, including authentication, authorization, PII
coverage, secret handling and database access controls, was not performed.
Those areas remain unverified. The API inventory consequently excludes
identity and approval-control endpoints. No comprehensive privacy or
production-readiness conclusion follows from this audit.

## Frontend

The Next.js app router lives in frontend/app. The root layout imports global
styles. Citizen pages use local React state for complaint analysis and document
understanding. Police drafting uses React state plus browser storage for draft
continuation. The preview generates PDF bytes through pdf-lib. Lawyer pages
call document and case APIs for upload, analysis and editing. The shared
frontend/lib/api.ts exposes Axios and Fetch clients. Package versions are
declared in frontend/package.json. See the component inventory for locations.

## Backend

backend/app/main.py mounts the functional routers both directly and under /api.
Pydantic models define request shapes, including ComplaintCreate and
IncidentAnalysisRequest. Handlers return dictionaries and use HTTPException for
errors. SQLAlchemy sessions are supplied through get_db. File parsing can run
as a FastAPI background task. This is process-local task execution, with no
durable queue established by the inspected path.

## Retrieval and generation

run_pipeline calls preprocessing, entity extraction, query generation and
retrieve. Retrieval supports dense Chroma queries and keyword and exact
paths. The hybrid branch may fill remaining slots with keyword matches.
Section-level RRF is conditional on pipeline options. Context packing precedes
analyze_incident. The analysis module defines multiple provider clients and
a failover client. skip_llm_analysis returns a deterministic candidate-based
fallback. Actual provider availability was not tested.

## Persistence

PostgreSQL is attempted by the configured SQLAlchemy engine. On connection
failure the code creates a local SQLite engine and attempts table creation.
MongoDB provides GridFS and named collections. The lawyer document flow
stores file bytes in GridFS and metadata in relational rows. See the database
architecture document for relationships and limitations.

## Operations

Root docker-compose.yml defines PostgreSQL 15, MongoDB 6, backend and frontend.
The separate shared/docker/docker-compose.yml defines PostgreSQL 16, MongoDB
7, Ollama and nginx alongside application services. The active deployment
variant and running service versions were not observed. /health, /health/db
and /health/mongo are defined in main.py. Environment configuration is
consumed by backend/app/core/config.py and frontend/lib/api.ts. The local
embedding path in retrieve_bns.py calls Ollama.

No application imports, service calls or tests were executed. Importing the
database modules can initialize connections or create SQLite tables. All
findings are based on read-only source inspection.
