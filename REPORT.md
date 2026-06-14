# Multi-Modal Enterprise Agent Report

## 1. Project Overview

This project implements a **Multi-Modal Enterprise AI Agent** capable of answering complex business and financial questions by combining:

* **Structured Data (SQL Database)** for numerical financial information
* **Unstructured Documents (PDF Reports)** using Retrieval-Augmented Generation (RAG)
* **LLM-based reasoning** using Gemini
* **Vector Search** using Qdrant
* **LangGraph orchestration** for agentic workflow

The system enables business users to ask questions such as:

> “What was Amazon revenue in 2024 and what risks were discussed in its financial report?”

The agent dynamically queries both SQL databases and document embeddings before generating a final financial analysis.

---

# 2. System Architecture Diagram

## Architecture Flow

```text
                  User Query
                       │
                       ▼
                FastAPI Endpoint
                       │
                       ▼
                  LangGraph Agent
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
    SQL Agent                  RAG Agent
(SQLite Database)          (Qdrant Vector DB)
         │                           │
         ▼                           ▼
 Financial Data            Semantic Search
         └─────────────┬─────────────┘
                       ▼
                 Supervisor Agent
                       │
                       ▼
                  Gemini LLM
                       │
                       ▼
                  Final Answer
```

### Components Used

| Component       | Technology                |
| --------------- | ------------------------- |
| API Layer       | FastAPI                   |
| Agent Framework | LangGraph                 |
| LLM             | Gemini API                |
| Embedding Model | all-MiniLM-L6-v2          |
| Vector Database | Qdrant                    |
| Database        | SQLite                    |
| Deployment      | Docker + Google Cloud Run |

---

# 3. Phase 1 — Vector ETL Pipeline

## Dataset

A dataset of financial PDF reports was collected and processed.

Example document types:

* Annual Reports
* Financial Statements
* Risk Analysis Reports
* Company Revenue Reports

A minimum of **10 documents** were cleaned before ingestion.

### Cleaning Process

The following preprocessing was applied:

* Removed empty pages
* Removed unnecessary whitespace
* Cleaned encoding issues
* Structured document text

### Semantic Chunking

Instead of fixed-size chunking, documents were split semantically into meaningful sections.

Example:

* Business Overview
* Revenue Analysis
* Risk Factors
* Financial Guidance

### Embedding Process

A local HuggingFace embedding model was used:

```python
all-MiniLM-L6-v2
```

Each chunk was embedded and inserted into **Qdrant**.

### Metadata Added

Every vector contains structured JSON metadata:

```json
{
  "company_name": "Amazon",
  "document_year": 2024,
  "document_type": "Annual Report"
}
```

---

# 4. Phase 2 — Agentic State Machine

The project uses **LangGraph** to orchestrate multiple agents.

## Tool 1 — execute_sql()

This tool queries a local SQLite database to retrieve structured financial data.

Example:

**Question:**

> What was Amazon revenue in 2024?

Generated SQL:

```sql
SELECT revenue
FROM revenue
WHERE company='Amazon'
AND year=2024;
```

### Error Recovery

SQL execution includes error handling:

* Invalid query recovery
* Missing table detection
* Retry loop for failed queries

---

## Tool 2 — search_vector_db()

This tool performs semantic search over Qdrant.

The workflow:

1. Parse user question
2. Extract metadata filters
3. Generate embeddings
4. Retrieve relevant chunks
5. Send context to LLM

### Metadata Filtering

Pydantic-based parsing extracts filters such as:

```json
{
  "company": "Amazon",
  "year": 2024
}
```

This ensures retrieval accuracy.

---

# 5. Phase 3 — Cloud Deployment & FinOps

## Dockerization

The system was containerized using Docker.

The FastAPI application runs inside a Docker container and exposes:

```text
http://localhost:8080
```

### Docker Components

* FastAPI
* LangGraph Agent
* Gemini API
* Qdrant Client
* SQLite

### Docker Compose

Docker Compose was used to run:

1. Fintech Agent Container
2. Qdrant Vector Database

Command used:

```bash
docker compose up -d
```

---

## Google Cloud Run Deployment

The container was deployed to **Google Cloud Run** using GCP Free Credits.

Deployment process:

1. Build Docker Image
2. Push image to Google Container Registry
3. Deploy to Cloud Run

Example deployment command:

```bash
gcloud run deploy fintech-agent \
--image gcr.io/[PROJECT_ID]/fintech-agent \
--platform managed \
--region us-central1 \
--allow-unauthenticated
```

---

## FinOps Tracking

Token/API usage cost is logged during execution.

Tracked metrics include:

* Prompt Tokens
* Completion Tokens
* Total Tokens
* Estimated Cost Per Query

Estimated Cost:

| Metric               | Cost          |
| -------------------- | ------------- |
| Cost Per Query       | ~$0.001–0.003 |
| Cost Per 100 Queries | ~$0.10–0.30   |

---

# 6. Phase 4 — RAGAS Evaluation

The system was tested using 5 business questions.

| Query                             | Faithfulness | Answer Relevance |
| --------------------------------- | ------------ | ---------------- |
| What was Amazon revenue in 2024?  | 9/10         | 9/10             |
| What risks does Amazon face?      | 8/10         | 9/10             |
| Summarize Amazon financial report | 8/10         | 8/10             |
| What was Apple hardware revenue?  | 8/10         | 8/10             |
| Explain supply chain risks        | 9/10         | 8/10             |

### Evaluation Summary

The agent produced relevant answers with minimal hallucination when document context was available.

Strengths:

* Strong semantic retrieval
* Good financial reasoning
* Multi-source answering

Limitations:

* SQL dependency issues if database schema changes
* Retrieval quality depends on document cleaning
* LLM availability may affect response reliability

---

# 7. Challenges Faced

During development, several engineering challenges occurred:

* Docker build dependency issues
* Gemini API model compatibility errors
* SQLite table path problems
* Qdrant retrieval integration bugs
* FastAPI container crashes

These were resolved through debugging, container rebuilding, and architecture refinement.

---

# 8. Conclusion

This project successfully demonstrates a **production-style Multi-Modal Enterprise AI Agent** capable of combining:

* SQL reasoning
* Vector database retrieval
* Financial report analysis
* LLM synthesis

The architecture provides a scalable approach for enterprise financial intelligence systems.
