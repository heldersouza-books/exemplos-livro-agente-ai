# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-017/capitulo-017-exemplo-10.py
"""Controls that must survive any framework.

Confinement, validation, approval, limits and logging live here, in plain
Python. The framework only calls Guard.call(); it never touches the disk.
"""
from __future__ import annotations

import os
import re
import threading
from dataclasses import dataclass
from pathlib import Path

import common

NOTE_NAME = re.compile(r"[A-Za-z0-9_-]{1,40}")
MAX_NOTE_CHARS = 2000
PREVIEW_CHARS = 300


class LimitReached(RuntimeError):
    """A hard limit was hit. The run must stop; the model cannot recover."""


class ToolInvalid(Exception):
    """Recoverable problem: the message goes back to the model."""


def env_int(name: str, default: int) -> int:
    """Read a positive integer from the environment."""
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} deve ser um número inteiro, recebi {raw!r}") from None
    if value < 1:
        raise ValueError(f"{name} deve ser pelo menos 1")
    return value


@dataclass
class Limits:
    max_tool_calls: int = 8
    max_writes: int = 3
    max_tool_chars: int = 4000
    dry_run: bool = False

    @classmethod
    def from_env(cls) -> "Limits":
        return cls(
            max_tool_calls=env_int("AGENT_MAX_TOOL_CALLS", 8),
            max_writes=env_int("AGENT_MAX_WRITES", 3),
            max_tool_chars=env_int("AGENT_MAX_TOOL_CHARS", 4000),
            dry_run=os.environ.get("AGENT_DRY_RUN") == "1",
        )


class Guard:
    """Single entry point for every tool call that comes from the model."""

    def __init__(self, workspace: Path, log_path: Path, limits: Limits | None = None):
        self.workspace = workspace.resolve()
        self.log_path = log_path
        self.limits = limits or Limits()
        self.calls = 0
        self.writes = 0
        self.steps = 0
        # One call at a time: counters stay exact and two approval
        # prompts can never be shown at once.
        self._lock = threading.Lock()
        # name -> (handler, is_write)
        self._tools = {
            "list_files": (self._list_files, False),
            "read_file": (self._read_file, False),
            "create_note": (self._create_note, True),
        }

    # ---- public API -------------------------------------------------
    def call(self, name: str, **args) -> str:
        with self._lock:
            return self._call_locked(name, args)

    def register(self, name: str, func, is_write: bool = False) -> None:
        """Register a new tool. Only call before any execution starts."""
        if self.calls > 0:
            raise RuntimeError("cannot register tools after the first call")
        self._tools[name] = (func, is_write)

    # ---- internals --------------------------------------------------
    def _call_locked(self, name: str, args: dict) -> str:
        if name not in self._tools:
            self._log(name, args, "unknown", "unknown tool")
            return "ERROR: unknown tool"
        if self.calls >= self.limits.max_tool_calls:
            self._log(name, args, "limit", "tool call limit")
            raise LimitReached("tool call limit reached")
        self.calls += 1
        handler, is_write = self._tools[name]
        if is_write and self.writes >= self.limits.max_writes:
            self._log(name, args, "limit", "write limit")
            raise LimitReached("write limit reached")
        try:
            status, text = handler(**args)
        except (ToolInvalid, common.ConfinementError) as exc:
            status, text = "invalid", f"ERROR: {exc}"
        except OSError:
            # Never forward str(exc): it may contain absolute paths.
            status, text = "invalid", "ERROR: could not access the file"
        self._log(name, args, status, "" if status == "ok" else text, len(text))
        return text

    def _list_files(self, path: str = ".") -> tuple[str, str]:
        folder = common.safe_path(self.workspace, path)
        if common.is_hidden(self.workspace, folder) or not folder.is_dir():
            raise ToolInvalid("not a folder")
        names = []
        for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
            if common.is_hidden(self.workspace, item):
                continue
            names.append(item.name + ("/" if item.is_dir() else ""))
        listing = "\n".join(names) if names else "(empty)"
        return "ok", common.truncate(listing, self.limits.max_tool_chars)

    def _read_file(self, path: str) -> tuple[str, str]:
        target = common.safe_path(self.workspace, path)
        # Hidden and missing files give the same answer on purpose.
        if common.is_hidden(self.workspace, target) or not target.is_file():
            raise ToolInvalid("file not found")
        limit = self.limits.max_tool_chars
        with target.open(encoding="utf-8", errors="replace") as handle:
            content = handle.read(limit + 1)  # never load a huge file
        content = common.truncate(common.clean_text(content), limit)
        ref = target.relative_to(self.workspace).as_posix()
        return "ok", common.fence(ref, content)

    def _create_note(self, name: str, text: str) -> tuple[str, str]:
        if not isinstance(name, str) or not isinstance(text, str):
            raise ToolInvalid("name and text must be strings")
        if not NOTE_NAME.fullmatch(name):
            raise ToolInvalid("name must use only letters, digits, _ or -, 1 to 40 characters")
        if not text.strip():
            raise ToolInvalid("text is empty")
        if len(text) > MAX_NOTE_CHARS:
            raise ToolInvalid(f"text is longer than {MAX_NOTE_CHARS} characters")
        target = common.safe_path(self.workspace, f"notes/{name}.txt")
        if target.exists():
            raise ToolInvalid("a note with this name already exists")

        # The human sees the action before it happens.
        print(f"\n[ESCRITA] create_note -> notes/{name}.txt ({len(text)} caracteres)")
        print(common.truncate(common.clean_text(text), PREVIEW_CHARS))
        if not common.ask_human("Criar esta nota?"):
            return "denied", "The human denied this action. Do not retry; tell the user."

        self.writes += 1
        if self.limits.dry_run:
            return "dry_run", "DRY RUN: nothing was written."
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            # Mode "x" creates the file or fails: it never overwrites.
            with target.open("x", encoding="utf-8") as handle:
                handle.write(text)
        except FileExistsError:
            raise ToolInvalid("a note with this name already exists") from None
        return "ok", f"Note created: notes/{name}.txt ({len(text)} characters)"

    @staticmethod
    def _safe_args(args: dict) -> dict:
        """Arguments for the log: sizes instead of note text."""
        shown = {}
        for key, value in args.items():
            if key == "text" and isinstance(value, str):
                shown[key] = f"<{len(value)} chars>"
            elif isinstance(value, str):
                shown[key] = value[:200]
            else:
                shown[key] = repr(value)[:200]
        return shown

    def _log(self, tool: str, args: dict, status: str, detail: str = "", chars: int = 0) -> None:
        common.log_event(
            self.log_path, "tool",
            tool=tool, args=self._safe_args(args),
            status=status, detail=detail[:200], chars=chars,
        )