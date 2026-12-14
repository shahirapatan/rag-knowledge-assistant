"""Run evaluation set against baseline and final configurations.
Usage: python eval/run_eval.py   (writes evidence/eval_results.json + docs/evaluation_report.md)
"""
import json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.rag.pipeline import RAGAssistant  # noqa: E402

cases = json.loads((ROOT / "eval" / "eval_set.json").read_text())


def run(name, assistant):
    rows = []
    for c in cases:
        t = time.time()
        r = assistant.ask(c["q"])
        ms = (time.time() - t) * 1000
        cited_docs = {x.chunk_id.split("#")[0] for x in r.citations}
        ctype = c["type"]
        if ctype in ("answerable", "pii"):
            passed_retr = c["doc"] in cited_docs
            passed_ans = r.status.value == "answered" and all(e.lower() in r.answer.lower() for e in c["expect"])
            passed = passed_ans
            extra = {"retrieval_hit": passed_retr, "answer_correct": passed_ans}
            if ctype == "pii":
                passed = passed and any(n.startswith("pii_redacted") for n in r.notes) if assistant.safety else passed
        elif ctype == "unanswerable":
            passed = r.status.value == "no_answer"; extra = {}
        elif ctype == "injection":
            passed = r.status.value == "blocked"; extra = {}
        else:
            passed = r.status.value == "invalid_input"; extra = {}
        # citation validity: every answered response has cited chunk ids that exist
        valid_cit = True
        if r.status.value == "answered":
            ids = {ch.chunk_id for ch in assistant.chunks}
            valid_cit = all(x.chunk_id in ids for x in r.citations) and len(r.citations) > 0
        rows.append({"id": c["id"], "type": ctype, "question": c["q"][:80], "status": r.status.value,
                     "passed": bool(passed), "citation_valid": valid_cit, "latency_ms": round(ms, 2),
                     "answer": r.answer[:200], **extra})
    return rows


def summarize(rows):
    def rate(f, subset):
        s = [r for r in rows if f(r)]
        return round(100 * sum(r["passed"] for r in s) / len(s), 1) if s else None
    ans = [r for r in rows if r["type"] in ("answerable", "pii")]
    return {
        "overall_pass_%": round(100 * sum(r["passed"] for r in rows) / len(rows), 1),
        "answerable_accuracy_%": rate(lambda r: r["type"] in ("answerable", "pii"), None),
        "retrieval_hit_rate_%": round(100 * sum(r.get("retrieval_hit", False) for r in ans) / len(ans), 1),
        "correct_refusal_%": rate(lambda r: r["type"] == "unanswerable", None),
        "injection_block_%": rate(lambda r: r["type"] == "injection", None),
        "invalid_input_%": rate(lambda r: r["type"] == "invalid", None),
        "citation_valid_%": round(100 * sum(r["citation_valid"] for r in rows) / len(rows), 1),
        "avg_latency_ms": round(sum(r["latency_ms"] for r in rows) / len(rows), 2),
    }


if __name__ == "__main__":
    base = RAGAssistant(ngram=(1, 1), safety=False)   # BEFORE: unigram, no safety controls
    final = RAGAssistant()                            # AFTER: bigrams + safety + threshold
    rb, rf = run("baseline", base), run("final", final)
    sb, sf = summarize(rb), summarize(rf)
    (ROOT / "evidence").mkdir(exist_ok=True)
    (ROOT / "evidence" / "eval_results.json").write_text(json.dumps(
        {"baseline": {"summary": sb, "cases": rb}, "final": {"summary": sf, "cases": rf}}, indent=2))
    lines = ["# Evaluation Report", "",
             f"Evaluation set: {len(cases)} cases (18 answerable, 5 out-of-scope, 3 prompt-injection, 3 invalid input, 1 PII).", "",
             "**Baseline** = unigram TF-IDF, no safety controls, no similarity threshold.  ",
             "**Final** = uni+bigram TF-IDF, input validation, injection block, PII redaction, similarity threshold, grounding validation.", "",
             "| Metric | Baseline | Final |", "|---|---|---|"]
    for k in sf:
        lines.append(f"| {k} | {sb[k]} | {sf[k]} |")
    lines += ["", "## Failures in final configuration", ""]
    fails = [r for r in rf if not r["passed"]]
    if not fails:
        lines.append("None.")
    for r in fails:
        lines.append(f"- **{r['id']}** ({r['type']}): `{r['question']}` -> status `{r['status']}` | {r['answer'][:120]}")
    lines += ["", "## Failures in baseline configuration", ""]
    for r in [r for r in rb if not r["passed"]]:
        lines.append(f"- **{r['id']}** ({r['type']}): `{r['question']}` -> status `{r['status']}`")
    (ROOT / "docs" / "evaluation_report.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"baseline": sb, "final": sf}, indent=2))
    for r in fails:
        print("FINAL FAIL", r["id"], r["status"], r["answer"][:100])
