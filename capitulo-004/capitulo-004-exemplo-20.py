# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-004/capitulo-004-exemplo-20.py
"""model_probe.py - measure a local model served by Ollama.

Python 3.11+, standard library only. Works on Windows, Linux and macOS.
Usage: python model_probe.py [model_name]
"""
import json
import sys
import time
import urllib.error
import urllib.request

BASE_URL = 'http://localhost:11434'
PROMPT = 'Em uma frase, o que é um agent de IA?'


class OllamaClient:
    """The only place that knows how to talk to this model server."""

    def __init__(self, base_url: str = BASE_URL) -> None:
        self.base_url = base_url

    def _request(self, path: str, payload: dict | None = None, timeout: int = 300) -> dict:
        data = json.dumps(payload).encode('utf-8') if payload is not None else None
        request = urllib.request.Request(
            self.base_url + path, data=data,
            headers={'Content-Type': 'application/json'},
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
        if not isinstance(result, dict):
            raise ValueError('A resposta do servidor deve ser um objeto JSON.')
        return result

    def list_models(self) -> list[str]:
        tags = self._request('/api/tags', timeout=5)
        models = tags.get('models', [])
        if not isinstance(models, list):
            raise ValueError('A lista de modelos recebida do servidor é inválida.')
        names = []
        for model_info in models:
            if not isinstance(model_info, dict) or not isinstance(model_info.get('name'), str):
                raise ValueError('Um item da lista de modelos recebida é inválido.')
            names.append(model_info['name'])
        return names

    def chat(self, model: str, messages: list[dict]) -> dict:
        payload = {'model': model, 'messages': messages, 'stream': False}
        return self._request('/api/chat', payload)


def format_pt_number(value: int | float, decimals: int = 0) -> str:
    formatted = f'{value:,.{decimals}f}'
    return formatted.replace(',', '\0').replace('.', ',').replace('\0', '.')


def main() -> int:
    client = OllamaClient()

    try:
        installed = client.list_models()
    except urllib.error.HTTPError as exc:
        print(f'O servidor respondeu HTTP {exc.code} ao listar os modelos.')
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f'Não foi possível acessar o Ollama em {BASE_URL}: {exc}')
        print('O servidor está em execução? Tente: ollama serve')
        return 1
    except (ValueError, UnicodeDecodeError) as exc:
        print(f'A resposta do servidor ao listar modelos é inválida: {exc}')
        return 1

    print('Modelos instalados:', ', '.join(installed) or '(nenhum)')
    model = sys.argv[1] if len(sys.argv) > 1 else (installed[0] if installed else None)
    if model is None:
        print('Nenhum modelo instalado. Execute: ollama pull <modelo>')
        return 1

    print(f'Testando o modelo: {model}')
    started = time.perf_counter()
    try:
        reply = client.chat(model, [{'role': 'user', 'content': PROMPT}])
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            print(f'Modelo não encontrado. Confira o nome com: ollama list')
        else:
            print(f'O servidor respondeu HTTP {exc.code}.')
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f'A solicitação falhou: {exc}')
        return 1
    except (ValueError, UnicodeDecodeError) as exc:
        print(f'A resposta do servidor é inválida: {exc}')
        return 1
    wall_seconds = time.perf_counter() - started

    message = reply.get('message')
    if not isinstance(message, dict) or not isinstance(message.get('content'), str):
        print('A resposta não contém o texto esperado em message.content.')
        return 1
    answer = message['content'].strip()

    def metric(name: str) -> int:
        value = reply.get(name, 0)
        return value if type(value) is int and value >= 0 else 0

    prompt_tokens = metric('prompt_eval_count')
    output_tokens = metric('eval_count')
    gen_seconds = metric('eval_duration') / 1e9
    load_seconds = metric('load_duration') / 1e9
    speed = output_tokens / gen_seconds if gen_seconds > 0 else 0.0

    print()
    print('Resposta:', answer)
    print()
    print(f'Tempo total:             {format_pt_number(wall_seconds, 2)} s')
    print(f'Tempo de carga do modelo: {format_pt_number(load_seconds, 2)} s (maior na primeira chamada)')
    print(f'Tokens de entrada:       {format_pt_number(prompt_tokens)}')
    print(f'Tokens de saída:         {format_pt_number(output_tokens)}')
    print(f'Velocidade de geração:   {format_pt_number(speed, 1)} tokens/s')
    return 0


if __name__ == '__main__':
    sys.exit(main())