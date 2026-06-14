# FinTech AI Analyst

A Multi-Modal Enterprise AI Agent that answers business questions using:

* Structured SQL data
* Unstructured PDF reports
* LangGraph orchestration
* Qdrant vector database
* Gemini LLM

## Features

* Financial document RAG
* SQL querying
* LangGraph orchestration
* FastAPI endpoint
* Dockerized deployment
* Qdrant vector search

## Setup

### Clone repository

```bash
git clone https://github.com/yourusername/fintech-ai-analyst.git
cd fintech-ai-analyst
```

### Start Qdrant

```bash
docker compose up -d
```

### Build API

```bash
docker build -t fintech-agent .
```

### Run API

```bash
docker run -p 8080:8080 --env-file .env fintech-agent
```

### API Query

```bash
curl -X POST http://localhost:8080/query \
-H "Content-Type: application/json" \
-d "{\"question\":\"What are Amazon revenue risks in 2024?\"}"
```

## Architecture

1. PDFs are cleaned and embedded using MiniLM.
2. Embeddings stored in Qdrant.
3. LangGraph agent routes query.
4. SQL + Vector search executed.
5. Gemini synthesizes answer.

## Tech Stack

* Python
* LangGraph
* FastAPI
* Qdrant
* SQLite
* Sentence Transformers
* Docker
* Google Gemini

## 👥 Team Members

* **Victor Battu**
* **Sirajuddin Shaik**
