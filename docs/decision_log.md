# Decision Log
| # | Decision | Alternatives | Reason / trade-off |
|---|---|---|---|
| 1 | Section-level chunking by heading | Fixed 500-token windows | Policies are heading-structured; cleaner citations. Won't scale to unstructured PDFs. |
| 2 | TF-IDF vectors instead of neural embeddings | sentence-transformers + Chroma/FAISS | Runs offline, deterministic, mentor can reproduce with `pip install`. Lower semantic recall (no synonyms). Retriever is a small class so it can be swapped. |
| 3 | Added bigrams | Unigrams only | Captures phrases like "sick leave", "home office". Measured in baseline vs final. |
| 4 | Similarity threshold 0.20 | No threshold / LLM judge | Chosen after trying sample in/out-of-scope questions (France=0.0, Tesla=0.158, true questions ≥0.22). Cheap and explainable; borderline cases can be missed. |
| 5 | Extractive generator as default, LLM optional | LLM only | Zero hallucination by construction, no API key needed. Less fluent answers. LLM path uses grounded prompt + same validation. |
| 6 | Pydantic rule "answered ⇒ citations" | Trust the generator | Enforces grounding at the schema level. |
| 7 | Regex prompt-injection filter | LLM classifier | Transparent and testable; can be bypassed by paraphrase (see limitations). |
| 8 | Redact PII before retrieval and logging | Log raw | Privacy / data-integrity requirement. |
| 9 | Eval includes baseline vs final | Final only | Satisfies "compare before vs after" extension. |
| 10 | Kept failing case U05 in eval set | Tune until 100% | Honest reporting; shows limitation rather than overfitting to the test set. |
