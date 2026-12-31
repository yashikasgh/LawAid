# LawAid database architecture

## Relational layer

backend/app/core/database.py initializes a SQLAlchemy engine against
settings.DATABASE_URL and tests it with SELECT 1. On failure it uses
backend/lawaid.db as SQLite and attempts Base.metadata.create_all. The
repository contains Alembic migrations under backend/alembic/versions.
The active database and applied migration revision were not queried.

| Table | Model | Relationships and contents |
|---|---|---|
| complaints | backend/app/models/complaint.py | user_id references users.id; text, status and section metadata |
| fir_registry | backend/app/models/fir_registry.py | unique fir_id, officer_id, station and status fields |
| fir_drafts | backend/app/models/fir_draft.py | officer_id references users.id; serialized draft data |
| saved_firs | backend/app/models/saved_fir.py | user_id references users.id; optional GridFS file ID and analysis text |
| lawyer_cases | backend/app/models/lawyer_case.py | lawyer_id references users.id |
| case_documents | backend/app/models/case_document.py | case_id references lawyer_cases.id, uploaded_by references users.id, storage_ref identifies file bytes |
| case_analyses | backend/app/models/lawyer_workflow.py | unique case_id references lawyer_cases.id; serialized analysis |
| case_timeline_events | backend/app/models/lawyer_workflow.py | case_id references lawyer_cases.id and optional source_document_id references case_documents.id |
| case_summaries | backend/app/models/lawyer_workflow.py | unique case_id references lawyer_cases.id |
| chat_sessions | backend/app/models/chat.py | user_id and serialized messages; MongoDB also has a chat_sessions collection |

These are declared model relationships. Live schema consistency and data
ownership enforcement were not verified.

## Document and vector stores

backend/app/core/mongo.py initializes PyMongo and GridFS. The chat and draft
routers use chat_sessions and fir_drafts collections respectively. GridFS stores
file bytes referenced by relational metadata. The lawyer document handler uses
fs.put and fs.get. AI retrieval uses a persistent Chroma collection through
retrieve_bns.py. The research snapshot is separate from the application path.

Backup schedules, restore tests, retention and cross-store reconciliation
were not established by this source inspection.
