# Project 1: RAG Knowledge Assistant
**Arrowstack – Generative AI 1-Month Internship | Foundation / Core Industry Task**

A retrieval-augmented assistant that answers employee questions about company policy **only from approved documents**, always with **citations**, and with **safety controls** (prompt-injection blocking, PII redaction, out-of-scope refusal, grounding validation). Includes an evaluation set, automated tests, a FastAPI service and a decision log.

## 1. Quick start
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python demo.py                      # scripted demo (5 questions)
python demo.py "How many sick leave days do I get?"
python eval/run_eval.py             # regenerates evidence/eval_results.json + docs/evaluation_report.md
python -m pytest -q                 # 15 tests
uvicorn src.rag.api:app --reload    # API at http://127.0.0.1:8000/docs
```
API example:
```bash
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
     -d '{"question":"What is the minimum password length?"}'
```
Optional LLM mode: `pip install anthropic` and `export ANTHROPIC_API_KEY=...` – the LLM is then used under a strict grounded system prompt; output is still schema-validated. Without a key, the deterministic extractive generator is used (fully offline, reproducible).

## 2. Scenario, stakeholder, benefit
- **Stakeholder:** HR / employees of a mid-size company; secondary: the policy owner.
- **Decision enabled:** employees get instant, sourced answers (leave, remote work, expenses, security, conduct, benefits) instead of raising HR tickets.
- **Measurable benefit:** fewer repetitive HR queries; every answer traceable to a policy section.
- **Success criteria:** ≥95% correct on answerable questions, 100% of injection attempts blocked, 100% of answers cited, out-of-scope questions refused.

## 3. Architecture
```
question -> validate -> injection check -> PII redaction -> TF-IDF vector search (top-3)
         -> similarity threshold (refuse if < 0.20) -> generator (extractive | optional LLM)
         -> Pydantic schema validation (answer must have citations) -> JSON response + audit log
```
Details: `docs/architecture.md`.

## 4. Results (30-case evaluation set)
| Metric | Baseline | Final |
|---|---|---|
| Overall pass | 86.7% | **96.7%** |
| Answerable accuracy | 100% | 100% |
| Retrieval hit rate | 100% | 100% |
| Prompt-injection blocked | 0% | **100%** |
| Correct refusal (out-of-scope) | 80% | 80% |
| Answers with valid citations | 100% | 100% |

One known failure (U05: region-specific question answered from generic policy) is disclosed in `docs/limitations.md`.

## 5. Repository layout
```
data/policies/      6 policy documents (22 chunks)
src/rag/            ingest, retriever, safety, generator, schemas, pipeline, api
eval/               eval_set.json (30 cases), run_eval.py
tests/              pytest suite (15 tests)
docs/               requirements, architecture, decision_log, evaluation_report, limitations, presentation_outline, viva_notes
evidence/           pytest output, demo output, eval results, API sample, audit log
demo.py             runnable demo
```

## 6. Notes on data
The six policy documents are **synthetic sample documents** written for this project (fictional company, INR amounts). Replace the files in `data/policies/` (markdown with `# Title` and `## Section` headings) to use real policies.
