import os
import re
import sqlite3
import logging
from pathlib import Path
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from src.agent.schemas import extract_vector_filter

logger = logging.getLogger(__name__)

DB_PATH = Path(os.getenv("SQLITE_DB_PATH", "data/financial.db"))
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = "financial_reports"
MAX_RETRIES = 3

_qdrant = None
_model = None

def get_qdrant():
    global _qdrant
    if _qdrant is None:
        _qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, timeout=30)
    return _qdrant

def get_model():
    global _model
    if _model is None:
        logger.info("Loading embedding model...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

SCHEMA = """
SQLite Tables:
- companies: id, ticker, name, sector, hq_country
- quarterly_revenue: company_id, fiscal_year, fiscal_quarter, total_revenue_bn, yoy_growth_pct, net_income_bn, operating_income_bn, gross_margin_pct
- revenue_segments: company_id, fiscal_year, fiscal_quarter, segment_name, segment_type, revenue_bn, yoy_growth_pct
- annual_summary: company_id, fiscal_year, total_revenue_bn, net_income_bn, rd_expense_bn, capex_bn, employees_thousands, market_cap_bn

segment_type values: hardware, software, services, cloud, ads, ecommerce
All revenue values are in billions USD. Always JOIN companies table.
"""

def generate_sql(question, error=""):
    from openai import OpenAI
    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.environ.get("NVIDIA_API_KEY"),
        timeout=15.0,
        max_retries=1
    )
    error_part = f"\nPrevious attempt failed: {error}\nFix the SQL." if error else ""
    prompt = f"""Generate a SQLite SQL query to answer this question.

{SCHEMA}

Question: {question}{error_part}

Rules: JOIN companies table, use ROUND(val,2), return SQL only no markdown."""
    response = client.chat.completions.create(
        model="deepseek-ai/deepseek-v4-flash",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    sql = response.choices[0].message.content.strip()
    sql = re.sub(r"<think>.*?</think>", "", sql, flags=re.DOTALL).strip()
    sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"^```\s*", "", sql)
    sql = re.sub(r"\s*```$", "", sql)
    sql = sql.strip()
    if not sql.upper().startswith("SELECT"):
        raise ValueError("Generated SQL does not start with SELECT.")
    return sql

def execute_sql(question):
    logger.info("[SQL Tool] Question: %s", question)
    if not DB_PATH.exists():
        return {"success": False, "error": "Database not found. Run scripts/create_sqlite_db.py", "result": [], "sql": "", "attempts": 0}
    last_error = ""
    last_sql = ""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            sql = generate_sql(question, last_error)
            last_sql = sql
            logger.info("[SQL Tool] Attempt %d SQL: %s", attempt, sql[:100])
            conn = sqlite3.connect(f"file:{DB_PATH.absolute()}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchall()
            columns = [d[0] for d in cur.description] if cur.description else []
            conn.close()
            result = [dict(zip(columns, row)) for row in rows]
            logger.info("[SQL Tool] Success. Rows: %d", len(result))
            return {"success": True, "sql": sql, "result": result, "row_count": len(result), "error": None, "attempts": attempt}
        except Exception as e:
            last_error = str(e)
            logger.warning("[SQL Tool] Attempt %d failed: %s", attempt, e)
    return {"success": False, "sql": last_sql, "result": [], "error": last_error, "attempts": MAX_RETRIES}

def search_vector_db(query, top_k=5):
    logger.info("[Vector Tool] Query: %s", query)
    vf = extract_vector_filter(query)
    logger.info("[Vector Tool] Filter: company=%s year=%s quarter=%s", vf.company_name, vf.document_year, vf.quarter)
    model = get_model()
    embedding = model.encode(vf.search_query, normalize_embeddings=True).tolist()
    conditions = []
    if vf.company_name:
        conditions.append(FieldCondition(key="company_name", match=MatchValue(value=vf.company_name)))
    if vf.document_year:
        conditions.append(FieldCondition(key="document_year", match=MatchValue(value=vf.document_year)))
    if vf.quarter:
        conditions.append(FieldCondition(key="quarter", match=MatchValue(value=vf.quarter)))
    qdrant_filter = Filter(must=conditions) if conditions else None
    try:
        client = get_qdrant()
        if hasattr(client, 'query_points'):
            res = client.query_points(collection_name=COLLECTION_NAME, query=embedding, query_filter=qdrant_filter, limit=top_k, with_payload=True, score_threshold=0.2)
            results = res.points if hasattr(res, 'points') else res
        else:
            results = client.search(collection_name=COLLECTION_NAME, query_vector=embedding, query_filter=qdrant_filter, limit=top_k, with_payload=True, score_threshold=0.2)
        formatted = [{"score": round(r.score, 4), "text": r.payload.get("text",""), "company_name": r.payload.get("company_name"), "filename": r.payload.get("filename")} for r in results]
        logger.info("[Vector Tool] Found %d results", len(formatted))
        return {"success": True, "results": formatted, "result_count": len(formatted), "search_query": vf.search_query, "error": None}
    except Exception as e:
        logger.error("[Vector Tool] Error: %s", e)
        return {"success": False, "results": [], "error": str(e), "result_count": 0}
