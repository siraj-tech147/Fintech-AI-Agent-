import os
from dotenv import load_dotenv
load_dotenv()

import logging
from typing import Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Agent API starting...")
    if not os.environ.get("NVIDIA_API_KEY"):
        logger.error("NVIDIA_API_KEY not set!")
    logger.info("Pre-loading models...")
    try:
        from src.agent.tools import get_model
        get_model()
    except Exception as e:
        logger.error("Failed to load model: %s", e)
    yield
    logger.info("Agent API stopping...")


app = FastAPI(title="Enterprise Agent API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.mount("/static", StaticFiles(directory="src/frontend"), name="static")

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=2000)


class QueryResponse(BaseModel):
    query: str
    answer: str
    used_sql: bool
    used_vector_search: bool
    total_tokens: int
    cost_usd: float
    execution_time_s: float


@app.get("/")
async def root():
    return FileResponse("src/frontend/index.html")


@app.get("/health")
async def health():
    from pathlib import Path
    db_ok = Path(os.getenv("SQLITE_DB_PATH", "data/financial.db")).exists()
    qdrant_ok = False
    try:
        from src.agent.tools import get_qdrant
        client = get_qdrant()
        client.get_collections()
        qdrant_ok = True
    except Exception:
        pass
    return {"status": "healthy" if db_ok and qdrant_ok else "degraded", "sqlite": db_ok, "qdrant": qdrant_ok}


@app.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    logger.info("Query received: %s", request.query[:80])
    try:
        from src.agent.graph import run_agent
        result = run_agent(request.query)
    except Exception as e:
        logger.error("Agent error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    usage = result.get("token_usage", {})
    logger.info("[FinOps] tokens=%d cost=$%.6f time=%.2fs",
                usage.get("total_tokens", 0), usage.get("cost_usd", 0), result.get("execution_time_s", 0))
    return QueryResponse(
        query=request.query,
        answer=result.get("final_answer", "No answer generated."),
        used_sql=result.get("requires_sql", False) and result.get("sql_result", {}).get("success", False),
        used_vector_search=result.get("requires_vector", False) and result.get("vector_result", {}).get("success", False),
        total_tokens=usage.get("total_tokens", 0),
        cost_usd=round(usage.get("cost_usd", 0.0), 8),
        execution_time_s=result.get("execution_time_s", 0),
    )

@app.post("/query/stream")
async def stream_query_agent(request: QueryRequest):
    logger.info("Stream Query received: %s", request.query[:80])
    from fastapi.responses import StreamingResponse
    from src.agent.graph import stream_agent
    
    def generate():
        try:
            for chunk in stream_agent(request.query):
                yield chunk
        except Exception as e:
            logger.error("Streaming Agent error: %s", e, exc_info=True)
            import json
            yield json.dumps({"type": "error", "message": str(e)}) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8080")), reload=False)