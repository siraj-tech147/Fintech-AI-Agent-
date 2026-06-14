import os
import json
import time
import logging
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from src.agent.tools import execute_sql, search_vector_db

logger = logging.getLogger(__name__)

GEMINI_INPUT_COST_PER_M  = 0.075
GEMINI_OUTPUT_COST_PER_M = 0.30


class AgentState(TypedDict):
    user_query: str
    requires_sql: bool
    requires_vector: bool
    sql_question: str
    vector_question: str
    sql_result: dict
    vector_result: dict
    final_answer: str
    token_usage: dict
    execution_time_s: float
    error: str


def call_llm(prompt, system=""):
    from openai import OpenAI
    import re
    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.environ.get("NVIDIA_API_KEY"),
        timeout=15.0,
        max_retries=1
    )
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = client.chat.completions.create(
        model="deepseek-ai/deepseek-v4-flash",
        messages=messages,
        temperature=0.1
    )
    text = response.choices[0].message.content.strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    try:
        inp = response.usage.prompt_tokens
        out = response.usage.completion_tokens
    except Exception:
        inp = len(prompt.split()) * 4 // 3
        out = len(text.split()) * 4 // 3
    cost = (inp / 1_000_000) * GEMINI_INPUT_COST_PER_M + (out / 1_000_000) * GEMINI_OUTPUT_COST_PER_M
    return text, inp, out, cost


def route_query(state: AgentState) -> AgentState:
    logger.info("[Agent] Routing query: %s", state["user_query"][:80])
    prompt = f"""You are a financial AI router. Analyze this query and decide what data sources are needed.

Query: "{state['user_query']}"

Data sources:
1. SQLite Database: structured numbers — revenue, growth rates, segment data for Apple, Microsoft, Amazon, NVIDIA, Tesla, Meta, Alphabet, JPMorgan (2023-2024)
2. Vector Database: full text of 10 financial reports — earnings reports, annual reports, market outlooks, supply chain risk assessments

Respond ONLY with valid JSON no backticks:
{{
  "requires_sql": true or false,
  "requires_vector": true or false,
  "sql_question": "specific numerical question or empty string",
  "vector_question": "specific qualitative question or empty string",
  "reasoning": "brief explanation"
}}"""
    text, inp, out, cost = call_llm(prompt)
    try:
        decision = json.loads(text.replace("```json","").replace("```","").strip())
    except Exception:
        decision = {"requires_sql": True, "requires_vector": True, "sql_question": state["user_query"], "vector_question": state["user_query"], "reasoning": "fallback"}
    existing = state.get("token_usage", {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0})
    return {
        "requires_sql": decision.get("requires_sql", False),
        "requires_vector": decision.get("requires_vector", False),
        "sql_question": decision.get("sql_question", ""),
        "vector_question": decision.get("vector_question", ""),
        "token_usage": {"input_tokens": existing["input_tokens"] + inp, "output_tokens": existing["output_tokens"] + out, "total_tokens": existing.get("total_tokens",0) + inp + out, "cost_usd": existing["cost_usd"] + cost}
    }


def run_sql_tool(state: AgentState) -> AgentState:
    if not state.get("requires_sql") or not state.get("sql_question"):
        return {"sql_result": {"success": False, "skipped": True, "result": []}}
    result = execute_sql(state["sql_question"])
    return {"sql_result": result}


def run_vector_tool(state: AgentState) -> AgentState:
    if not state.get("requires_vector") or not state.get("vector_question"):
        return {"vector_result": {"success": False, "skipped": True, "results": []}}
    result = search_vector_db(state["vector_question"])
    return {"vector_result": result}


def synthesize_answer(state: AgentState) -> AgentState:
    logger.info("[Agent] Synthesizing answer")
    sql_section = ""
    if state.get("sql_result", {}).get("success"):
        rows = state["sql_result"].get("result", [])
        sql_section = f"\nDATA FROM DATABASE:\n{json.dumps(rows, indent=2)}\n"
    vector_section = ""
    if state.get("vector_result", {}).get("success"):
        excerpts = []
        for r in state["vector_result"].get("results", [])[:4]:
            excerpts.append(f"[{r.get('company_name')} | {r.get('filename')}]\n{r.get('text','')}")
        vector_section = f"\nDOCUMENT EXCERPTS:\n" + "\n---\n".join(excerpts)
    prompt = f"""You are a financial analyst. Answer this question using only the data provided.

QUESTION: {state["user_query"]}
{sql_section}
{vector_section}

Instructions:
- Answer directly and completely
- Cite specific numbers with units like $21.2 billion
- If data is missing say so honestly
- Be concise but thorough"""
    answer, inp, out, cost = call_llm(prompt, system="You are an expert financial analyst. Be accurate. Never hallucinate numbers.")
    existing = state.get("token_usage", {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0})
    total_tokens = existing["total_tokens"] + inp + out
    total_cost = existing["cost_usd"] + cost
    logger.info("[FinOps] Total tokens: %d | Cost: $%.6f", total_tokens, total_cost)
    return {
        "final_answer": answer,
        "token_usage": {"input_tokens": existing["input_tokens"]+inp, "output_tokens": existing["output_tokens"]+out, "total_tokens": total_tokens, "cost_usd": total_cost}
    }


def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("route_query", route_query)
    graph.add_node("run_sql_tool", run_sql_tool)
    graph.add_node("run_vector_tool", run_vector_tool)
    graph.add_node("synthesize_answer", synthesize_answer)
    graph.set_entry_point("route_query")
    graph.add_edge("route_query", "run_sql_tool")
    graph.add_edge("route_query", "run_vector_tool")
    graph.add_edge("run_sql_tool", "synthesize_answer")
    graph.add_edge("run_vector_tool", "synthesize_answer")
    graph.add_edge("synthesize_answer", END)
    return graph.compile()


def run_agent(query: str) -> dict:
    start = time.time()
    agent = build_agent()
    initial_state: AgentState = {
        "user_query": query,
        "requires_sql": False,
        "requires_vector": False,
        "sql_question": "",
        "vector_question": "",
        "sql_result": {},
        "vector_result": {},
        "final_answer": "",
        "token_usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0},
        "execution_time_s": 0.0,
        "error": "",
    }
    result = agent.invoke(initial_state)
    result["execution_time_s"] = round(time.time() - start, 2)
    return result

def stream_agent(query: str):
    start = time.time()
    agent = build_agent()
    current_state: AgentState = {
        "user_query": query,
        "requires_sql": False,
        "requires_vector": False,
        "sql_question": "",
        "vector_question": "",
        "sql_result": {},
        "vector_result": {},
        "final_answer": "",
        "token_usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0},
        "execution_time_s": 0.0,
        "error": "",
    }
    
    yield json.dumps({"type": "status", "message": "🧠 Routing query..."}) + "\n"
    
    has_yielded_synthesis = False

    for chunk in agent.stream(current_state, stream_mode="updates"):
        for node_name, update in chunk.items():
            current_state.update(update)
            
            if node_name == "route_query":
                req_sql = update.get("requires_sql", False)
                req_vec = update.get("requires_vector", False)
                if req_sql and req_vec:
                    yield json.dumps({"type": "status", "message": "⚡ Executing SQL and Vector Search concurrently..."}) + "\n"
                elif req_sql:
                    yield json.dumps({"type": "status", "message": "📊 Executing SQL query..."}) + "\n"
                elif req_vec:
                    yield json.dumps({"type": "status", "message": "📑 Searching documents..."}) + "\n"
                else:
                    yield json.dumps({"type": "status", "message": "✨ Synthesizing answer..."}) + "\n"
            
            elif node_name in ("run_sql_tool", "run_vector_tool"):
                if not has_yielded_synthesis:
                    # We only want to yield this once, even though two tools might finish
                    yield json.dumps({"type": "status", "message": "✨ Synthesizing final answer..."}) + "\n"
                    has_yielded_synthesis = True

    current_state["execution_time_s"] = round(time.time() - start, 2)
    yield json.dumps({
        "type": "result",
        "answer": current_state.get("final_answer", "No answer generated."),
        "used_sql": current_state.get("requires_sql", False),
        "used_vector_search": current_state.get("requires_vector", False),
        "total_tokens": current_state.get("token_usage", {}).get("total_tokens", 0),
        "cost_usd": round(current_state.get("token_usage", {}).get("cost_usd", 0.0), 8),
        "execution_time_s": current_state["execution_time_s"]
    }) + "\n"


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    query = "What was Apple total hardware revenue in Q3 2023 and what did their report say about supply chain risks?"
    result = run_agent(query)
    print("\n" + "="*60)
    print("ANSWER:", result["final_answer"])
    print("TOKENS:", result["token_usage"]["total_tokens"])
    print("COST:  $", round(result["token_usage"]["cost_usd"], 6))
    print("TIME:  ", result["execution_time_s"], "seconds")
