# Viva / Interview Preparation
- **Problem & success?** Employees waste time on policy questions; success = correct, cited answers, refusal when unknown, no unsafe behaviour (targets in requirements.md).
- **Biggest-impact decision?** Grounding by design: similarity threshold + "answered ⇒ citations" schema + extractive generation. Adding injection/safety lifted overall pass 86.7% → 96.7%.
- **How validated?** 30-case eval set (answerable, out-of-scope, injection, invalid, PII), 15 pytest tests, baseline vs final comparison, audit log.
- **Edge cases/limits?** Empty/long input, PII in query, injection, out-of-scope, region-specific question (U05 fails), synonyms (phishing example).
- **10× scale?** Persisted vector DB, ANN index, caching, async ingestion, replicas, metadata filters.
- **To a non-technical stakeholder:** "It's a search assistant that only reads from our approved policies, shows where each answer came from, and says 'I don't know' instead of guessing."
- **Most independent problem-solving?** Picking the refusal threshold using real score distributions, and deciding to keep a failing test case rather than overfit.
- **Why TF-IDF not embeddings?** Offline/reproducible for review; swap-in point documented; trade-off is synonym recall.
