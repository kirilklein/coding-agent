"""Filesystem and shell tools for the coding agent."""

from __future__ import annotations

import subprocess
from pathlib import Path

from langchain_core.tools import tool


@tool
def read_file(path: str) -> str:
    """Read the full contents of a text file at the given path."""
    return Path(path).expanduser().read_text()


@tool
def write_file(path: str, content: str) -> str:
    """Write content to a file, creating parent directories as needed. Overwrites existing files."""
    file_path = Path(path).expanduser()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content)
    return f"wrote {len(content)} chars to {path}"


@tool
def list_dir(path: str = ".") -> str:
    """List the entries in a directory, one per line. Directories end with '/'."""
    entries = []
    for entry in sorted(Path(path).expanduser().iterdir()):
        entries.append(f"{entry.name}/" if entry.is_dir() else entry.name)
    return "\n".join(entries) if entries else "(empty)"


@tool
def run_bash(command: str) -> str:
    """Run a shell command and return its combined stdout+stderr. Times out after 60 seconds."""
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    output = result.stdout + result.stderr
    return f"exit={result.returncode}\n{output}" if output else f"exit={result.returncode}"


ALL_TOOLS = [read_file, write_file, list_dir, run_bash]
