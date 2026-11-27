# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-014/capitulo-014-exemplo-09.py
"""Tool registry for Chapter 13: typed schemas, validation, one write tool."""
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

WORKSPACE = Path(os.environ.get("AGENT_WORKSPACE", "workspace")).resolve()
MAX_NOTE_CHARS = 2000         # also the most a human must read to approve
MAX_SEARCH_BYTES = 1_000_000  # larger files are skipped by search_text
NAME_PATTERN = r"[a-z0-9][a-z0-9_-]{0,39}"
WIN_RESERVED = r"con|prn|aux|nul|com[1-9]|lpt[1-9]"  # device names on Windows


def safe_path(rel: str) -> Path:
    """Resolve a path; refuse anything outside the workspace or secret files."""
    target = (WORKSPACE / rel).resolve()
    if not target.is_relative_to(WORKSPACE):
        raise ValueError("path is outside the workspace")
    if target.name.lower().startswith(".env"):
        raise ValueError("secret files are blocked")
    return target


def list_files(path: str = ".") -> str:
    """List the entries of a folder inside the workspace."""
    folder = safe_path(path)
    if not folder.is_dir():
        raise ValueError("not a folder")
    names = [p.name + ("/" if p.is_dir() else "") for p in sorted(folder.iterdir())
             if not p.name.lower().startswith(".env")]
    return "\n".join(names) or "(empty folder)"


def read_file(path: str) -> str:
    """Return the text of a file inside the workspace."""
    target = safe_path(path)
    if not target.is_file():
        raise ValueError("not a file")
    return target.read_text(encoding="utf-8", errors="replace")


def search_text(query: str, max_results: int = 20) -> str:
    """Case-insensitive search; lines as 'file:line: text' plus a total."""
    needle, hits, total = query.lower(), [], 0
    for file in sorted(WORKSPACE.rglob("*")):
        if (not file.is_file() or file.name.lower().startswith(".env")
                or not file.resolve().is_relative_to(WORKSPACE)
                or file.stat().st_size > MAX_SEARCH_BYTES):
            continue  # folders, secrets, links pointing outside, huge files
        rel = file.relative_to(WORKSPACE).as_posix()
        text = file.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            if needle in line.lower():
                total += 1
                if len(hits) < max_results:
                    hits.append(f"{rel}:{number}: {line.strip()}")
    return "\n".join(hits + [f"total matches: {total}"])


def create_note(name: str, text: str, extension: str = "md") -> str:
    """Create a NEW note in workspace/notes. It never overwrites a file."""
    if not re.fullmatch(NAME_PATTERN, name) or re.fullmatch(WIN_RESERVED, name):
        raise ValueError("invalid name: use a-z, 0-9, '_' or '-' (max 40)")
    if extension not in ("md", "txt"):
        raise ValueError("extension must be md or txt")
    if not 0 < len(text) <= MAX_NOTE_CHARS:
        raise ValueError(f"text must have 1 to {MAX_NOTE_CHARS} characters")
    target = safe_path(f"notes/{name}.{extension}")
    target.parent.mkdir(exist_ok=True)
    try:
        with target.open("x", encoding="utf-8") as fh:  # "x": fail if it exists
            fh.write(text)
    except FileExistsError:
        raise ValueError("a note with this name already exists") from None
    return f"OK: created notes/{name}.{extension} ({len(text)} chars)"


def preview_note(args: dict) -> str:
    """Describe exactly what create_note will do, for the human to approve."""
    return (f"Criar arquivo: notes/{args['name']}.{args['extension']}\n"
            f"Tamanho: {len(args['text'])} caracteres\n"
            f"--- conteúdo ---\n{args['text']}\n----------------")


@dataclass(frozen=True)
class Tool:
    """One tool: what the model sees, plus the policy around it."""
    name: str
    description: str
    parameters: dict                         # JSON Schema, type=object
    func: Callable[..., str]
    writes: bool = False                     # True -> needs human approval
    preview: Optional[Callable[[dict], str]] = None
    hidden: tuple = ()                       # parameters never written to the log


def _object(properties: dict, required: list) -> dict:
    """Build a closed object schema (unknown parameters are rejected)."""
    return {"type": "object", "properties": properties,
            "required": required, "additionalProperties": False}


TOOLS = {t.name: t for t in [
    Tool("list_files",
         "List the entries of one folder; folders end with '/'. Use '.' for "
         "the root. Call this before reading a file you have not seen listed.",
         _object({"path": {"type": "string", "default": ".", "maxLength": 200,
                           "description": "Relative folder, e.g. '.' or 'notes'."}},
                 []),
         list_files),
    Tool("read_file",
         "Read one text file by relative path, e.g. 'about.txt'. Long output "
         "is truncated. Use search_text first to locate a specific fact.",
         _object({"path": {"type": "string", "maxLength": 200,
                           "description": "Relative file path in the workspace."}},
                 ["path"]),
         read_file),
    Tool("search_text",
         "Case-insensitive text search (not a regex) in all files. Returns "
         "lines as 'file:line: text' and a final 'total matches: N'.",
         _object({"query": {"type": "string", "minLength": 1, "maxLength": 100,
                            "description": "Text to look for."},
                  "max_results": {"type": "integer", "minimum": 1, "maximum": 50,
                                  "default": 20,
                                  "description": "Maximum lines to return."}},
                 ["query"]),
         search_text),
    Tool("create_note",
         "Create a NEW note in the 'notes' folder. Fails if the name exists. "
         "A human must approve it. Use only when the user asks to save "
         "something.",
         _object({"name": {"type": "string", "pattern": NAME_PATTERN,
                           "description": "Lowercase file name, no extension."},
                  "text": {"type": "string", "minLength": 1,
                           "maxLength": MAX_NOTE_CHARS,
                           "description": "The note content."},
                  "extension": {"type": "string", "enum": ["md", "txt"],
                                "default": "md"}},
                 ["name", "text"]),
         create_note, writes=True, preview=preview_note, hidden=("text",)),
]}

TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool}


def check_value(rule: dict, value) -> str:
    """Return a description of the problem, or '' when the value is fine."""
    kind = rule["type"]
    if not isinstance(value, TYPES[kind]) or (
            isinstance(value, bool) and kind in ("integer", "number")):
        return f"must be of type {kind}"
    if "enum" in rule and value not in rule["enum"]:
        return "must be one of: " + ", ".join(map(str, rule["enum"]))
    if kind == "string":
        if len(value) < rule.get("minLength", 0):
            return f"must have at least {rule['minLength']} characters"
        if len(value) > rule.get("maxLength", len(value)):
            return f"must have at most {rule['maxLength']} characters"
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            return "has an invalid format"
    if kind in ("integer", "number"):
        if value < rule.get("minimum", value):
            return f"must be at least {rule['minimum']}"
        if value > rule.get("maximum", value):
            return f"must be at most {rule['maximum']}"
    return ""


def validate_args(schema: dict, args) -> dict:
    """Check args against the schema subset; return them with defaults filled."""
    if not isinstance(args, dict):
        raise ValueError("arguments must be a JSON object")
    props, errors, clean = schema["properties"], [], {}
    errors += [f"unknown parameter '{k}'" for k in args if k not in props]
    errors += [f"missing required parameter '{k}'"
               for k in schema.get("required", []) if k not in args]
    for key, rule in props.items():
        if key not in args:
            if "default" in rule:
                clean[key] = rule["default"]
            continue
        problem = check_value(rule, args[key])
        if problem:
            errors.append(f"'{key}' {problem}")
        else:
            clean[key] = args[key]
    if errors:
        raise ValueError("invalid arguments: " + "; ".join(errors))
    return clean