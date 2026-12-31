# Step 4 exploratory run log

Finalized UTC: `2026-12-30T19:44:56.275032+00:00`.

Original collection remained at 536 records with unchanged logical content hash `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e`. Isolated copy contains 536 records.

The model digest recorded in collection metadata is `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, but the local Ollama service did not answer the digest/list check. E2–E4 stopped before embedding or fallback.

The first runner process completed E1 and wrote the failure rows, but raised a final reporting `NameError`; source/target integrity was then independently re-read and verified by this finalizer. Retrieval was not repeated.

No legal labels, source mappings, AI preliminary predictions, or external API calls were used. Official benchmark preflight remains BLOCKED.
