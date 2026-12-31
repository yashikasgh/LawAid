# LawAid implementation gaps

## Confirmed functional limitations

| Gap | Source evidence | Impact |
|---|---|---|
| Audio transcription is absent | backend/app/routers/police.py:330–385 returns 501 for non-.txt files | Audio input cannot be transcribed by this endpoint |
| Parser-level entity extraction is a stub | backend/app/services/case_document_parser.py:92–94 returns an empty list | Structured extraction must use the separate downstream path |
| Local relational fallback changes storage backend | backend/app/core/database.py:22–47 creates SQLite after connection failure | Data may reside in a different store from the intended PostgreSQL deployment |
| Document processing uses process-local background tasks | backend/app/routers/lawyer_documents.py:289 uses add_task | Durable job recovery is not established by this path |
| Compose variants differ | docker-compose.yml and shared/docker/docker-compose.yml | Deployment configuration must be identified for a reproducible installation |

## Unverified deployment evidence

The active deployment, database migration state, provider availability, OCR
language installation, end-to-end operation and backup restoration were not
tested. No production readiness conclusion can be made. Security and privacy
controls were outside the assessment scope.
