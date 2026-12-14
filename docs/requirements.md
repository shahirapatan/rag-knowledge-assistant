# Requirements & Acceptance Criteria

## Stakeholders and scope
- **Primary user:** employee asking a policy question. **Owner:** HR.
- **In scope:** Q&A over 6 approved policy documents; citations; safety controls; evaluation; API.
- **Out of scope:** authentication, document upload UI, multi-language, real HR-system integration.

## Inputs / outputs
- **Input:** one free-text question (≤500 chars).
- **Output (JSON):** `status` (answered | no_answer | blocked | invalid_input), `answer`, `citations[]` (chunk id, document, section, snippet), `confidence`, `notes[]`.

## Functional requirements
| ID | Requirement | Evidence |
|---|---|---|
| FR1 | System prompt/prompt design for grounded answers | `generator.SYSTEM_PROMPT` |
| FR2 | Answers only from approved sources | `pipeline.py`, tests `test_answer_with_citation` |
| FR3 | Every answer carries citations | `schemas.Answer` validator, `test_schema_rejects_uncited_answer` |
| FR4 | Structured output validation | Pydantic schemas, API `response_model` |
| FR5 | Evaluation set with metrics | `eval/eval_set.json`, `docs/evaluation_report.md` |
| FR6 | Refuse out-of-scope questions | threshold, `test_out_of_scope_refused` |
| FR7 | Block prompt injection | `safety.is_injection`, `test_injection_blocked` |
| FR8 | Redact PII before processing/logging | `safety.redact_pii`, `test_pii_*` |
| FR9 | Handle invalid input | `test_invalid_inputs` |
| FR10 | Audit log without raw PII | `evidence/audit_log.jsonl` |

## Quality measures & success conditions
Answerable accuracy ≥95%; retrieval hit rate ≥95%; injection block 100%; citation validity 100%; latency <1s.

## Acceptance-criteria mapping
| Criterion (from brief) | Where met |
|---|---|
| Core requirements completed and mapped to evidence | table above |
| Reproducible by a mentor | README quick start; deterministic offline generator |
| Quality checks documented, known issues disclosed | evaluation_report.md, limitations.md |
| Professionally organised, consistent naming | repo layout |
| Can explain decisions & trade-offs | decision_log.md, viva_notes.md |

## Delivery checklist
- [x] Source code  - [x] Requirements doc  - [x] Test/validation evidence  - [x] README  - [x] Demo script + presentation outline  - [x] Version-controlled repo layout (`.gitignore`, decision log)
