# Architecture

| Stage | Module | Purpose |
|---|---|---|
| Ingest | `ingest.py` | Reads markdown, splits by `##` heading into section chunks with ids like `leave_policy#1` |
| Index | `retriever.py` | TF-IDF (uni+bi-grams, sublinear tf, light plural stemming, stop-words) over title+section+text |
| Safety | `safety.py` | Length/type validation, injection regex list, PII redaction (email, phone, Aadhaar-like) |
| Retrieve | `retriever.py` | Cosine similarity, top-3 |
| Guard | `pipeline.py` | If top score < 0.20 → `no_answer` |
| Generate | `generator.py` | Extractive sentence selection (default) or LLM under grounded system prompt (optional) |
| Validate | `schemas.py` | Pydantic: answered ⇒ ≥1 citation; confidence in [0,1] |
| Serve | `api.py` | FastAPI `/health`, `/ask` |
| Audit | `pipeline._log` | JSONL: redacted question, status, sources, latency |

**Why section chunks:** policies are short, heading-structured; a section is a self-contained unit and gives readable citations.
**Data model:** `Chunk(chunk_id, document, section, text)` → `Citation` → `Answer`.
