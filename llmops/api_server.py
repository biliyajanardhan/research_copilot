from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from llmops.guardrails import validate_and_sanitize_query
from llmops.rag_pipeline import GroundedResearchCopilot

app = FastAPI(title="Enterprise Research Copilot (LLMOps API)", version="1.0.0")
copilot = GroundedResearchCopilot()

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=1000)
    top_k: int = Field(default=2, ge=1, le=5)

class CitationItem(BaseModel):
    doc_id: str
    title: str
    retrieval_score: float

class QueryResponse(BaseModel):
    sanitized_query: str
    answer: str
    citations: list[CitationItem]
    faithfulness_score: float
    grounded: bool
    latency_ms: float

@app.get("/health")
def health():
    return {"status": "healthy", "service": "research-copilot-llmops"}

@app.post("/query", response_model=QueryResponse)
def run_query(request: QueryRequest):
    is_safe, sanitized, reason = validate_and_sanitize_query(request.query)
    if not is_safe:
        raise HTTPException(status_code=400, detail=reason)
    result = copilot.query(sanitized, top_k=request.top_k)
    return QueryResponse(sanitized_query=sanitized, **result)
