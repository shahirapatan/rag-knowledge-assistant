"""FastAPI service. Run: uvicorn src.rag.api:app --reload"""
from fastapi import FastAPI
from .pipeline import RAGAssistant
from .schemas import Answer, AskRequest

app = FastAPI(title="RAG Knowledge Assistant", version="1.0.0")
assistant = RAGAssistant(audit=True)


@app.get("/health")
def health():
    return {"status": "ok", "chunks_indexed": len(assistant.chunks)}


@app.post("/ask", response_model=Answer)
def ask(req: AskRequest):
    return assistant.ask(req.question)
