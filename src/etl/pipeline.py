import os
import re
import json
import hashlib
import uuid
import logging
from pathlib import Path

import nltk
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

RAW_DATA_DIR = Path("data/raw")
PROCESSED_DATA_DIR = Path("data/processed")
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = "financial_reports"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

COMPANY_KEYWORDS = {
    "apple": "Apple Inc.",
    "microsoft": "Microsoft Corporation",
    "amazon": "Amazon.com Inc.",
    "nvidia": "NVIDIA Corporation",
    "tesla": "Tesla Inc.",
    "meta": "Meta Platforms Inc.",
    "google": "Alphabet Inc.",
    "alphabet": "Alphabet Inc.",
    "jpmorgan": "JPMorgan Chase",
    "supply_chain": "Industry Report",
    "tech_sector": "Industry Report",
}


def clean_text(raw_text):
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = text.strip()
    return text


def extract_metadata(filename):
    stem = Path(filename).stem.lower()
    metadata = {
        "filename": filename,
        "company_name": "Unknown",
        "document_year": "Unknown",
        "document_type": "Report",
        "quarter": None,
    }
    for key, company in COMPANY_KEYWORDS.items():
        if key in stem:
            metadata["company_name"] = company
            break
    year_match = re.search(r"(20\d{2})", stem)
    if year_match:
        metadata["document_year"] = year_match.group(1)
    for q in ["q1", "q2", "q3", "q4"]:
        if q in stem:
            metadata["quarter"] = q.upper()
            metadata["document_type"] = f"Quarterly Report {q.upper()}"
            break
    if "annual" in stem:
        metadata["document_type"] = "Annual Report"
    if "outlook" in stem:
        metadata["document_type"] = "Market Outlook"
    if "risk" in stem or "supply" in stem:
        metadata["document_type"] = "Risk Assessment"
    return metadata


def chunk_text(text, metadata, doc_idx):
    chunks = []
    paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 80]
    chunk_counter = 0
    for para_idx, para in enumerate(paragraphs):
        sentences = sent_tokenize(para)
        window_size = 6
        overlap = 2
        if len(sentences) <= window_size:
            chunk_text_str = " ".join(sentences)
            if len(chunk_text_str.split()) >= 15:
                chunk_id = uuid.uuid4().hex
                chunks.append({
                    "id": chunk_id,
                    "text": chunk_text_str,
                    "metadata": {**metadata, "para_index": para_idx, "chunk_index": chunk_counter}
                })
                chunk_counter += 1
        else:
            start = 0
            while start < len(sentences):
                end = min(start + window_size, len(sentences))
                window = sentences[start:end]
                chunk_text_str = " ".join(window)
                if len(chunk_text_str.split()) >= 15:
                    chunk_id = uuid.uuid4().hex
                    chunks.append({
                        "id": chunk_id,
                        "text": chunk_text_str,
                        "metadata": {**metadata, "para_index": para_idx, "chunk_index": chunk_counter}
                    })
                    chunk_counter += 1
                start += max(1, window_size - overlap)
    return chunks


def run_pipeline():
    logger.info("Starting ETL Pipeline")
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, timeout=30)
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )
        logger.info("Created collection: %s", COLLECTION_NAME)

    logger.info("Loading embedding model...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    raw_files = sorted(RAW_DATA_DIR.glob("*.txt"))
    logger.info("Found %d documents", len(raw_files))

    all_chunks = []
    for doc_idx, filepath in enumerate(raw_files):
        logger.info("[%d/%d] %s", doc_idx + 1, len(raw_files), filepath.name)
        raw_text = filepath.read_text(encoding="utf-8")
        cleaned = clean_text(raw_text)
        (PROCESSED_DATA_DIR / filepath.name).write_text(cleaned, encoding="utf-8")
        metadata = extract_metadata(filepath.name)
        chunks = chunk_text(cleaned, metadata, doc_idx)
        all_chunks.extend(chunks)
        logger.info("  -> %d chunks", len(chunks))

    logger.info("Embedding %d chunks...", len(all_chunks))
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, batch_size=32, show_progress_bar=True, normalize_embeddings=True)

    logger.info("Inserting into Qdrant...")
    points = [
        PointStruct(
            id=all_chunks[i]["id"],
            vector=embeddings[i].tolist(),
            payload={"text": all_chunks[i]["text"], **all_chunks[i]["metadata"]},
        )
        for i in range(len(all_chunks))
    ]
    batch_size = 64
    for i in range(0, len(points), batch_size):
        client.upsert(collection_name=COLLECTION_NAME, points=points[i:i+batch_size])

    count = client.count(collection_name=COLLECTION_NAME)
    logger.info("ETL complete. Vectors in Qdrant: %d", count.count)


if __name__ == "__main__":
    run_pipeline()