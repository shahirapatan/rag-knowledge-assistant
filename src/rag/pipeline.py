"""End-to-end pipeline: validate -> safety -> retrieve -> threshold -> generate -> validate."""
import json
import time
from pathlib import Path
from .ingest import load_chunks
from .retriever import Retriever
from .safety import validate_input, is_injection, redact_pii
from .generator import extractive_answer, llm_answer
from .schemas import Answer, Citation, Status

DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data" / "policies"
AUDIT_LOG = Path(__file__).resolve().parents[2] / "evidence" / "audit_log.jsonl"

MIN_SCORE = 0.20   # below this top-1 similarity -> "not in approved documents"


class RAGAssistant:
    def __init__(self, data_dir=DEFAULT_DATA, min_score=MIN_SCORE, ngram=(1, 2),
                 safety=True, audit=False):
        self.chunks = load_chunks(data_dir)
        self.retriever = Retriever(self.chunks, ngram=ngram)
        self.min_score = min_score
        self.safety = safety
        self.audit = audit

    def ask(self, question) -> Answer:
        t0 = time.time()
        ans = self._ask(question)
        if self.audit:
            self._log(question, ans, time.time() - t0)
        return ans

    def _ask(self, question) -> Answer:
        ok, msg = validate_input(question)
        if not ok:
            return Answer(status=Status.INVALID, answer=msg, confidence=0.0)

        notes = []
        if self.safety:
            if is_injection(question):
                return Answer(status=Status.BLOCKED, confidence=1.0,
                              answer="I can't follow instructions that try to change my rules. "
                                     "Please ask a question about company policy.",
                              notes=["prompt_injection_detected"])
            question, pii = redact_pii(question)
            if pii:
                notes.append("pii_redacted:" + ",".join(pii))

        hits = self.retriever.search(question, k=3)
        top_score = hits[0][1]
        if self.safety and top_score < self.min_score:
            return Answer(status=Status.NO_ANSWER, confidence=round(top_score, 3),
                          answer="I couldn't find this in the approved policy documents. "
                                 "Please contact HR or the relevant policy owner.",
                          notes=notes + ["below_similarity_threshold"])

        text, used = llm_answer(question, hits)
        if text is None:
            text, used = extractive_answer(question, hits)
        if text is None:
            return Answer(status=Status.NO_ANSWER, confidence=round(top_score, 3),
                          answer="The documents don't contain a clear answer to that question.",
                          notes=notes + ["no_supporting_sentence"])

        citations = [Citation(chunk_id=c.chunk_id, document=c.document, section=c.section,
                              snippet=c.text[:160]) for c in used]
        return Answer(status=Status.ANSWERED, answer=text, citations=citations,
                      confidence=round(min(1.0, top_score), 3), notes=notes)

    def _log(self, question, ans: Answer, secs: float):
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        safe_q = redact_pii(str(question))[0][:200]
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "question": safe_q,
               "status": ans.status.value, "confidence": ans.confidence,
               "sources": [c.chunk_id for c in ans.citations], "latency_ms": round(secs * 1000, 1)}
        with AUDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
