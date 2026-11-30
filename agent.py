"""Build a ReAct-style coding agent backed by a local Ollama model."""

from __future__ import annotations

from langchain_ollama import ChatOllama
from langgraph.prebuilt import ToolNode, create_react_agent

from tools import ALL_TOOLS

SYSTEM_PROMPT = """You are a concise coding assistant running locally.
You have these tools: read_file, write_file, list_dir, run_bash.

Rules:
- Prefer reading a file before editing it.
- Keep changes small and focused.
- When writing code, write full file contents with write_file.
- After making a change, verify it (run_bash or read_file).
- Stop and answer once the user's request is done.
"""


def build_agent(model: str = "gemma4:e2b", base_url: str = "http://localhost:11434"):
    llm = ChatOllama(model=model, base_url=base_url, temperature=0)
    tool_node = ToolNode(ALL_TOOLS, handle_tool_errors=True)
    return create_react_agent(llm, tool_node, prompt=SYSTEM_PROMPT)
