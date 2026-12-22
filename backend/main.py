from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from app.routes.tickets import router as tickets_router
from app.routes.auth import router as auth_router
from app.routes.agents import router as agents_router
from app.routes.analytics import router as analytics_router
from app.dependencies import require_roles
from app.rag.vector_store import index_knowledge
from app.rag.retriever import retrieve_knowledge
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Customer Support Optimization",
    version="1.0.0",
    description="Sequential CrewAI support triage and response drafting",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(tickets_router)
app.include_router(auth_router)
app.include_router(agents_router)
app.include_router(analytics_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/knowledge/reindex")
def reindex_knowledge(user: dict = Depends(require_roles("admin"))):
    try:
        return {"indexed_chunks": index_knowledge()}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/knowledge/search")
def search_local_knowledge(
    query: str = Query(min_length=1, max_length=2000),
    limit: int = Query(4, ge=1, le=20),
    user: dict = Depends(require_roles("admin", "agent")),
):
    """Inspect local RAG retrieval without running the language model."""
    try:
        return {"query": query, "results": retrieve_knowledge(query, limit)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
