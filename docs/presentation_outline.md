# Final Presentation / Demo Outline (8–10 min)
1. **Problem & stakeholder** – HR tickets on repeated policy questions; goal: sourced instant answers.
2. **Success criteria** – accuracy ≥95%, 100% injection block, 100% cited.
3. **Architecture** – diagram from `docs/architecture.md`.
4. **Key decisions** – section chunking, TF-IDF offline, threshold, extractive-by-default.
5. **Safety controls** – validation, injection, PII, refusal, schema grounding.
6. **Live demo** – `python demo.py` (answer, refusal, injection, PII) + `/docs` Swagger.
7. **Evaluation** – baseline 86.7% → final 96.7%; injection 0% → 100%.
8. **Limitations** – U05, vocabulary mismatch; what I would fix next.
9. **Roadmap** – embeddings + vector DB, auth, versioning, monitoring.
10. **Q&A** – see `docs/viva_notes.md`.
