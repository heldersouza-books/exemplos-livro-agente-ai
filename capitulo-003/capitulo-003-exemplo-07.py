# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-003/capitulo-003-exemplo-07.py
"""anatomy_agent.py - the parts of an agent, driven by a fake model.

Python 3.11+, standard library only. Works on Windows, Linux and macOS.
"""
import json
import platform
from pathlib import Path

MAX_STEPS = 8          # stop criterion 1: step limit
TOKEN_BUDGET = 1500    # stop criterion 2: total tokens we allow ourselves to send
CONTEXT_LIMIT = 300    # max tokens kept in the context window
MEMORY_FILE = Path('agent_memory.json')  # long-term memory: fixed name, current folder

# ---------- Part 2: system prompt ----------
SYSTEM_PROMPT = (
    'Você é um agente cuidadoso. Responda somente com JSON. '
    'Para usar uma ferramenta: {"action": "tool", "tool": "<name>", "args": {...}}. '
    'Para concluir: {"action": "finish", "answer": "<text>"}. '
    'Nunca invente ferramentas. Pare assim que cumprir o objetivo.'
)


# ---------- Part 4: long-term memory (a small JSON file) ----------
def load_memory() -> dict:
    if MEMORY_FILE.exists():
        try:
            data = json.loads(MEMORY_FILE.read_text(encoding='utf-8'))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return {}  # invalid memory is treated as empty, never trusted
        return data if isinstance(data, dict) else {}
    return {}


def save_memory(data: dict) -> None:
    MEMORY_FILE.write_text(json.dumps(data, indent=2), encoding='utf-8')


# ---------- Part 3: tools, each with a contract ----------
def tool_get_os() -> str:
    return f'{platform.system()} {platform.release()}'


def tool_recall(key: str) -> str:
    return str(load_memory().get(key, 'NÃO_ENCONTRADO'))


def tool_remember(key: str, value: str) -> str:
    data = load_memory()
    data[key] = value
    save_memory(data)
    return f'armazenado {key}'


TOOLS = {
    'get_os': {'fn': tool_get_os, 'params': {},
               'description': 'Return the operating system name and release.'},
    'recall': {'fn': tool_recall, 'params': {'key': str},
               'description': 'Read a value from long-term memory.'},
    'remember': {'fn': tool_remember, 'params': {'key': str, 'value': str},
                 'description': 'Store a value in long-term memory.'},
}


def validate_args(name: str, args: object) -> str | None:
    """Return an error message, or None if the arguments are acceptable."""
    spec = TOOLS[name]['params']
    if not isinstance(args, dict):
        return 'args deve ser um objeto JSON'
    if set(args) != set(spec):
        return f'argumentos esperados {sorted(spec)}, recebidos {sorted(args)}'
    for key, expected_type in spec.items():
        if not isinstance(args[key], expected_type):
            return f'argumento {key} deve ser do tipo {expected_type.__name__}'
    return None


# ---------- Context window: tokens and trimming ----------
def estimate_tokens(text: str) -> int:
    """Rough heuristic (~4 characters per token). Real tokenizers differ."""
    return max(1, len(text) // 4)


def context_tokens(messages: list[dict]) -> int:
    return sum(estimate_tokens(m['content']) for m in messages)


def trim_context(messages: list[dict]) -> None:
    """Drop the oldest messages after the system prompt and the goal."""
    while context_tokens(messages) > CONTEXT_LIMIT and len(messages) > 2:
        removed = messages.pop(2)
        print(f'   [contexto] limite excedido; mensagem mais antiga removida ({removed["role"]})')


# ---------- Part 1: the fake model (a real LLM replaces this in Chapter 12) ----------
def fake_model(messages: list[dict], inject_fault: bool) -> str:
    assistant_texts = [m['content'] for m in messages if m['role'] == 'assistant']
    tool_texts = [m['content'] for m in messages if m['role'] == 'tool']

    def called(name: str) -> bool:
        return any(f'"tool": "{name}"' in text for text in assistant_texts)

    def result_of(name: str) -> str | None:
        prefix = f'{name} -> '
        for text in reversed(tool_texts):
            if text.startswith(prefix):
                return text[len(prefix):]
        return None

    previous = result_of('recall') or ''
    run_number = int(previous) + 1 if previous.isdigit() else 1

    if inject_fault and not assistant_texts:
        return 'Vou começar verificando o sistema operacional.'  # not JSON, on purpose
    if not called('get_os'):
        return json.dumps({'action': 'tool', 'tool': 'get_os', 'args': {}})
    if not called('recall'):
        return json.dumps({'action': 'tool', 'tool': 'recall', 'args': {'key': 'run_count'}})
    if not called('remember'):
        return json.dumps({'action': 'tool', 'tool': 'remember',
                           'args': {'key': 'run_count', 'value': str(run_number)}})
    answer = f'Sistema: {result_of("get_os") or "desconhecido"}; esta é a execução número {run_number}.'
    return json.dumps({'action': 'finish', 'answer': answer})


# ---------- Control: never trust the model's output ----------
def parse_decision(raw: str) -> tuple[dict | None, str | None]:
    try:
        decision = json.loads(raw)
    except json.JSONDecodeError:
        return None, 'JSON inválido'
    if not isinstance(decision, dict) or decision.get('action') not in ('tool', 'finish'):
        return None, 'ação desconhecida'
    if decision['action'] == 'tool':
        name = decision.get('tool')
        if not isinstance(name, str) or name not in TOOLS:
            return None, f'ferramenta desconhecida: {name}'
        problem = validate_args(name, decision.get('args', {}))
        if problem:
            return None, problem
    elif not isinstance(decision.get('answer'), str):
        return None, 'a resposta final deve ser um texto'
    return decision, None


# ---------- The loop ----------
def run_agent(goal: str, inject_fault: bool = False) -> str:
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': f'Objetivo: {goal}'},
    ]
    seen_actions: set[str] = set()  # lives OUTSIDE the context: trimming cannot erase it
    spent = 0

    for step in range(1, MAX_STEPS + 1):
        trim_context(messages)
        tokens_now = context_tokens(messages)
        spent += tokens_now
        print(f'[etapa {step}] contexto ~{tokens_now} tokens (total enviado ~{spent})')
        if spent > TOKEN_BUDGET:
            return 'INTERROMPIDO: orçamento de tokens excedido.'

        raw = fake_model(messages, inject_fault)
        messages.append({'role': 'assistant', 'content': raw})
        print(f'[etapa {step}] resposta do modelo: {raw}')

        decision, error = parse_decision(raw)
        if error:
            print(f'[etapa {step}] pedido recusado: {error}')
            messages.append({'role': 'user',
                             'content': f'Erro: {error}. Responda somente no formato JSON descrito.'})
            continue

        if decision['action'] == 'finish':
            return str(decision.get('answer', ''))

        name, args = decision['tool'], decision.get('args', {})
        signature = json.dumps([name, args], sort_keys=True)
        if signature in seen_actions:
            return f'INTERROMPIDO: ação repetida {name} (laço detectado).'
        seen_actions.add(signature)

        try:
            result = TOOLS[name]['fn'](**args)
        except (OSError, TypeError, ValueError) as exc:
            result = f'ERRO: a ferramenta {name} falhou ({exc})'
        print(f'[etapa {step}] resultado da ferramenta: {result}')
        messages.append({'role': 'tool', 'content': f'{name} -> {result}'})

    return 'INTERROMPIDO: limite de etapas atingido.'


if __name__ == '__main__':
    final = run_agent('Informe o sistema operacional e quantas vezes este agent já foi executado')
    print()
    print('=== RESPOSTA FINAL ===')
    print(final)