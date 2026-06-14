import os
import json
from typing import Optional
from pydantic import BaseModel, Field


class VectorSearchFilter(BaseModel):
    company_name: Optional[str] = Field(default=None)
    document_year: Optional[str] = Field(default=None)
    document_type: Optional[str] = Field(default=None)
    quarter: Optional[str] = Field(default=None)
    search_query: str = Field(default="", description="Core semantic search phrase")


def extract_vector_filter(query: str) -> VectorSearchFilter:
    from openai import OpenAI
    import re
    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.environ.get("NVIDIA_API_KEY"),
        timeout=15.0,
        max_retries=1
    )
    prompt = f"""Extract metadata from this financial query and respond ONLY with JSON, no markdown, no backticks.

Query: "{query}"

JSON format:
{{
  "company_name": "Apple Inc." or null,
  "document_year": "2023" or null,
  "document_type": "Quarterly Report Q3" or null,
  "quarter": "Q3" or null,
  "search_query": "short semantic search phrase"
}}

Company options: "Apple Inc.", "Microsoft Corporation", "Amazon.com Inc.", "NVIDIA Corporation", "Tesla Inc.", "Meta Platforms Inc.", "Alphabet Inc.", "JPMorgan Chase"

JSON only:"""
    try:
        response = client.chat.completions.create(
            model="deepseek-ai/deepseek-v4-flash",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        text = response.choices[0].message.content.strip()
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
        text = text.replace("```json","").replace("```","").strip()
        data = json.loads(text)
        return VectorSearchFilter(**data)
    except Exception:
        return VectorSearchFilter(search_query=query)
