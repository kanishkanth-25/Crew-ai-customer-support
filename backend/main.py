from fastapi import FastAPI
from app.routes.tickets import router as tickets_router
from app.rag.vector_store import index_knowledge

app = FastAPI(title="Customer Support Optimization", version="1.0.0", description="Sequential CrewAI support triage and response drafting")
app.include_router(tickets_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/knowledge/reindex")
def reindex_knowledge():
    return {"indexed_files": index_knowledge()}
