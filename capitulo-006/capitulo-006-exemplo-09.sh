# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-006/capitulo-006-exemplo-09.sh
#!/usr/bin/env bash
# env_check.sh - read-only diagnostics for the Linux agent-dev environment
set -u

ok()   { echo "[ OK ] $1: $2"; }
fail() { echo "[FALHA] $1: $2"; }
warn() { echo "[AVISO] $1"; }

check_tool() {
  local name="$1" cmd="$2" output
  if ! command -v "$cmd" >/dev/null 2>&1; then
    fail "$name" 'não encontrado no PATH'
    return 0
  fi
  if ! output=$("$cmd" --version 2>&1); then
    fail "$name" 'o comando de versão falhou'
    return 0
  fi
  ok "$name" "$(printf '%s\n' "$output" | head -n 1)"
}

echo '=== Sistema operacional ==='
if [ -r /etc/os-release ]; then
  . /etc/os-release
  echo "${PRETTY_NAME:-desconhecido} ($(uname -m))"
else
  uname -a
fi
if grep -qi microsoft /proc/version 2>/dev/null; then
  echo '(executando dentro do WSL)'
fi
echo "Shell: ${SHELL:-desconhecido}"

echo
echo '=== Ferramentas ==='
check_tool python3 python3
if command -v python3 >/dev/null 2>&1; then
  if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
    warn 'Este livro requer Python 3.11 ou superior'
  fi
  if python3 -c 'import venv, ensurepip' 2>/dev/null; then
    ok venv 'venv e ensurepip disponíveis'
  else
    fail venv 'ausente (Debian/Ubuntu: sudo apt install python3-venv)'
  fi
fi
check_tool git git
check_tool curl curl
if command -v docker >/dev/null 2>&1; then
  check_tool docker docker
  case " $(id -nG) " in
    *' docker '*) warn 'seu usuário está no grupo docker (acesso equivalente a root)' ;;
  esac
else
  echo '[INFO] Docker não instalado (opcional até o Capítulo 7)'
fi

echo
echo '=== Política de pacotes Python ==='
if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PY'
import os
import sysconfig

marker = os.path.join(sysconfig.get_path('stdlib'), 'EXTERNALLY-MANAGED')
if os.path.exists(marker):
    print('Marcador EXTERNALLY-MANAGED presente: use sempre um ambiente virtual')
else:
    print('Marcador EXTERNALLY-MANAGED ausente: ainda assim, use sempre um ambiente virtual')
PY
fi

echo
echo '=== Identidade e disco ==='
echo "Usuário: $(id -un)  Grupos: $(id -nG)"
df -h . | tail -n 1