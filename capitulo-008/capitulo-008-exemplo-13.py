# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-008/capitulo-008-exemplo-13.py
"""config.py - load settings from environment variables and an optional .env file.

Python 3.11+, standard library only. Works on Windows, Linux and macOS.
Real environment variables win over values found in the .env file.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

VALID_PROVIDERS = ("ollama", "cloud")


class ConfigError(ValueError):
    """Raised when the configuration is missing or invalid."""


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a minimal .env file: KEY=VALUE lines, '#' comments, optional quotes."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            values[key] = value
    return values


@dataclass(frozen=True)
class Settings:
    provider: str = "ollama"
    model: str = "llama3.1"  # adjust to a model you actually have installed
    base_url: str = field(default="http://localhost:11434", repr=False)
    api_key: str = field(default="", repr=False)  # repr=False: never printed by accident
    max_steps: int = 10

    def describe(self) -> str:
        """Return a log-safe summary without secret values or URL details."""
        key_state = "definida" if self.api_key else "não definida"
        return (
            f"provider={self.provider} model={self.model} "
            f"max_steps={self.max_steps} api_key={key_state}"
        )


def load_settings(env_file: str | Path = ".env") -> Settings:
    """Build Settings from os.environ, falling back to the .env file, then defaults."""
    file_values = parse_env_file(Path(env_file))

    def get(name: str, default: str) -> str:
        return os.environ.get(name, file_values.get(name, default))

    provider = get("LLM_PROVIDER", "ollama").lower()
    if provider not in VALID_PROVIDERS:
        raise ConfigError(f"LLM_PROVIDER deve ser um de {VALID_PROVIDERS}; recebido '{provider}'")

    api_key = get("LLM_API_KEY", "")
    if provider == "cloud" and not api_key:
        raise ConfigError("LLM_API_KEY é obrigatória quando LLM_PROVIDER=cloud")

    try:
        max_steps = int(get("AGENT_MAX_STEPS", "10"))
    except ValueError as exc:
        raise ConfigError("AGENT_MAX_STEPS deve ser um número inteiro") from exc
    if max_steps < 1:
        raise ConfigError("AGENT_MAX_STEPS deve ser pelo menos 1")

    return Settings(
        provider=provider,
        model=get("LLM_MODEL", "llama3.1"),
        base_url=get("LLM_BASE_URL", "http://localhost:11434"),
        api_key=api_key,
        max_steps=max_steps,
    )


if __name__ == "__main__":
    print(load_settings().describe())