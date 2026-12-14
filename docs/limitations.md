# Known Limitations & Next Improvements

## Disclosed issues
1. **Region/entity-specific questions (eval U05):** "maternity leave in the Germany branch" is answered with the generic policy because the words overlap strongly. Fix: entity/scope check (detect unknown entity), or LLM-based answerability verification.
2. **Vocabulary mismatch:** TF-IDF can't match synonyms, e.g. "how soon should I report phishing" scored 0.17 (< 0.20) and is refused although the policy answers it. Fix: neural embeddings + hybrid BM25 retrieval.
3. **Injection filter is pattern-based:** paraphrased or non-English attacks can bypass it. Mitigation already in place: extractive generation can only quote approved text, and the LLM prompt treats the question as data.
4. **Evaluation set is small (30) and author-written**; 100% retrieval hit rate is likely optimistic. Needs an independent set from real HR tickets.
5. **Synthetic policies;** no versioning, access control or multi-language support.
6. **Optional LLM path is untested in CI** (needs an API key); the extractive path is what the evidence covers.

## Roadmap to production (security, scalability, governance, maintainability)
- **Retrieval:** sentence-transformer embeddings + vector DB (Chroma → pgvector/Qdrant), hybrid with BM25, reranker.
- **Scale to 10× documents/users:** persisted index, async batch ingestion, caching of frequent questions, horizontal API replicas behind a load balancer.
- **Security:** SSO/OIDC auth, role-based document access (filter at retrieval), rate limiting, secrets in a vault.
- **Governance:** document version + effective-date metadata, owner approval workflow, audit log to a secured store, periodic re-evaluation in CI with a regression gate.
- **Monitoring:** dashboards for refusal rate, low-confidence rate, thumbs-up/down feedback, latency.
