"""Interactive CLI for the Gemma coding agent."""

from __future__ import annotations

import sys

from langchain_core.messages import HumanMessage

from agent import build_agent


def stream_turn(agent, user_input: str, history: list) -> list:
    history.append(HumanMessage(content=user_input))
    final_state = None
    for chunk in agent.stream({"messages": history}, stream_mode="values"):
        final_state = chunk
        msg = chunk["messages"][-1]
        prefix = type(msg).__name__.replace("Message", "").lower()
        content = msg.content if isinstance(msg.content, str) else str(msg.content)
        tool_calls = getattr(msg, "tool_calls", None)
        if tool_calls:
            for call in tool_calls:
                print(f"[{prefix}] -> {call['name']}({call.get('args', {})})")
        elif content.strip():
            print(f"[{prefix}] {content}")
    return final_state["messages"] if final_state else history


def main() -> None:
    agent = build_agent()
    history: list = []
    print("gemma-coder ready. Ctrl-D or 'exit' to quit.\n")
    while True:
        try:
            user_input = input("you> ").strip()
        except EOFError:
            print()
            break
        if not user_input:
            continue
        if user_input in {"exit", "quit"}:
            break
        history = stream_turn(agent, user_input, history)
        print()


if __name__ == "__main__":
    sys.exit(main())
