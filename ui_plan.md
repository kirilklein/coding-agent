# UI Plan

Goal: make `main.py` pleasant to read during multi-turn sessions without
changing agent behavior. Small, reversible changes only.

## Dependency

- Add `rich` to `requirements.txt`. MIT, ~1 transitive dep, widely used.
- No other new deps.

## Visual model

Each turn has three kinds of output, each rendered distinctly:

| Kind             | Style                                                |
| ---------------- | ---------------------------------------------------- |
| User prompt      | Bold cyan `you›` prompt via `Console.input`          |
| Tool call        | Dim single line: `→ tool_name(args)` (gray)          |
| Tool result      | Dim single line: `✓ tool_name` + truncated preview   |
| Assistant reply  | Panel titled "gemma", markdown-rendered body         |
| Errors           | Red panel                                            |

Tool results get truncated to ~6 lines by default with a `… (+N lines)`
footer. Full output is still in the message history — this is display only.

## Changes to `main.py`

1. Create one module-level `Console` from rich.
2. Replace startup `print` with a short `Rule` + tagline.
3. Replace `input("you› ")` with `console.input("[bold cyan]you›[/] ")`.
4. Rewrite `stream_turn` to dispatch on message type:
   - `AIMessage` with `tool_calls` → dim arrow lines, one per call.
   - `ToolMessage` → dim check line + truncated preview.
   - `AIMessage` with content → `Panel(Markdown(content), title="gemma")`.
5. Wrap the stream loop in `console.status("thinking…")` so the user sees
   a spinner between the prompt and the first streamed chunk. Stop the
   status as soon as any content arrives.
6. Catch `KeyboardInterrupt` inside the turn loop to cancel the current
   turn without exiting the REPL. Ctrl-D / `exit` / `quit` still quit.

No changes to `agent.py` or `tools.py`.

## What we are NOT doing

- No token-level streaming rewrite. `stream_mode="values"` stays.
- No history persistence, no slash-commands, no themes config.
- No custom key bindings, no prompt_toolkit.
- No logging framework.

These are easy to add later if they turn out to be needed. YAGNI for now.

## Smoke test

After the change, run `python main.py` and check:

1. Banner renders, prompt is styled.
2. A simple request like `list files here` shows: spinner → dim tool
   call line → dim tool result line → gemma panel with the answer.
3. A request that triggers a tool error (e.g. `read /no/such/file`)
   shows the error as a tool result line, and the agent recovers in
   the same turn instead of crashing.
4. Ctrl-C during a turn returns to the prompt; Ctrl-D exits cleanly.
