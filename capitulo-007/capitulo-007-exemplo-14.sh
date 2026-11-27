# Agentes de IA na Prática
# Crie agentes autônomos em Python, do primeiro laço à produção
# Hélder Souza
# 2026
# © 2026 Hélder Souza. Todos os direitos reservados.
# Contato: helder.souza@mailfence.com

# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-007/capitulo-007-exemplo-14.sh
#!/usr/bin/env zsh
# env_check.zsh - read-only diagnostics for the macOS agent-dev environment.
# It only reads and reports; it changes nothing on the system.
# Target: macOS with zsh (the default shell). Python 3.11+ is required by the book.

ok()   { print -r -- "[ OK ] $1: $2"; }
fail() { print -r -- "[FALHA] $1: $2"; }
warn() { print -r -- "[AVISO] $1"; }
info() { print -r -- "[INFO] $1"; }

is_macos=0
[[ "$(uname -s)" == Darwin ]] && is_macos=1

# Without the Command Line Tools, /usr/bin/git and /usr/bin/python3 are only
# shims that open an installer dialog. We must not run them in that case.
have_clt=0
xcode-select -p >/dev/null 2>&1 && have_clt=1

check_tool() {
  local name="$1" cmd="$2" tool_path output
  tool_path="$(command -v "$cmd" 2>/dev/null)"
  if [[ -z "$tool_path" ]]; then
    fail "$name" "não encontrado no PATH"
    return 0
  fi
  if (( is_macos && ! have_clt )) && [[ "$tool_path" == /usr/bin/* ]]; then
    case "$cmd" in
      git|python3)
        fail "$name" "$tool_path é um shim; instale as Command Line Tools primeiro"
        return 0
        ;;
    esac
  fi
  if ! output=$("$cmd" --version 2>&1); then
    fail "$name" "o comando de versão falhou"
    return 0
  fi
  ok "$name" "$(print -r -- "$output" | head -n 1)"
}

print "=== Sistema operacional ==="
if command -v sw_vers >/dev/null 2>&1; then
  print "$(sw_vers -productName) $(sw_vers -productVersion) (compilação $(sw_vers -buildVersion))"
else
  uname -a
  warn "sw_vers não encontrado: este sistema pode não ser macOS"
fi
arch_now="$(uname -m)"
print "Arquitetura: $arch_now"
print "Shell: ${SHELL:-desconhecido}"

if (( is_macos )); then
  cpu="$(sysctl -n machdep.cpu.brand_string 2>/dev/null)"
  mem_bytes="$(sysctl -n hw.memsize 2>/dev/null)"
  [[ -n "$cpu" ]] && print "CPU: $cpu"
  [[ -n "$mem_bytes" ]] && print "Memória: $(( mem_bytes / 1073741824 )) GB"
  # Prints 1 when this process runs translated by Rosetta 2; the key does not
  # exist on Intel Macs, so errors are discarded.
  translated="$(sysctl -n sysctl.proc_translated 2>/dev/null)"
  if [[ "$translated" == 1 ]]; then
    warn "este shell está sob Rosetta 2 (x86_64 em Apple Silicon); confira os ajustes do Terminal"
  fi
fi
(( EUID == 0 )) && warn "executando como root: não rode agents ou Homebrew como root"

print
print "=== Ferramentas de desenvolvimento ==="
if (( is_macos )); then
  if (( have_clt )); then
    ok "xcode-select" "$(xcode-select -p)"
  else
    fail "xcode-select" "Command Line Tools não instaladas (execute: xcode-select --install)"
  fi
fi

if command -v brew >/dev/null 2>&1; then
  ok brew "$(brew --version 2>&1 | head -n 1)"
  brew_prefix="$(brew --prefix 2>/dev/null)"
  print "Prefixo do Homebrew: $brew_prefix"
  case "$arch_now:$brew_prefix" in
    arm64:/usr/local)
      warn "Apple Silicon com Homebrew em /usr/local (instalação Intel/Rosetta)" ;;
    x86_64:/opt/homebrew)
      warn "shell x86_64 usando o prefixo do Homebrew para Apple Silicon" ;;
  esac
else
  fail brew "não encontrado no PATH (consulte a seção 6.5)"
fi
if [[ -x /opt/homebrew/bin/brew && -x /usr/local/bin/brew ]]; then
  warn "duas instalações do Homebrew encontradas (/opt/homebrew e /usr/local); mantenha a que corresponde ao seu chip"
fi

check_tool git git
check_tool curl curl
check_tool python3 python3

if command -v python3 >/dev/null 2>&1 && { (( ! is_macos )) || (( have_clt )) || [[ "$(command -v python3)" != /usr/bin/* ]]; }; then
  print "Caminho do python3: $(command -v python3)"
  [[ "$(command -v python3)" == /usr/bin/python3 ]] && \
    warn "este é o python3 da Apple (Command Line Tools); o livro recomenda o do Homebrew"
  if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
    warn "Este livro requer Python 3.11 ou superior"
  fi
  if python3 -c 'import venv, ensurepip' 2>/dev/null; then
    ok venv "venv e ensurepip disponíveis"
  else
    fail venv "ausente ou incompleto"
  fi
fi

if command -v docker >/dev/null 2>&1; then
  check_tool docker docker
else
  info "Docker não instalado (opcional até o Capítulo 7)"
fi

print
print "=== Política de pacotes Python ==="
if command -v python3 >/dev/null 2>&1 && { (( ! is_macos )) || (( have_clt )) || [[ "$(command -v python3)" != /usr/bin/* ]]; }; then
  python3 - <<'PY'
import os
import sysconfig

marker = os.path.join(sysconfig.get_path('stdlib'), 'EXTERNALLY-MANAGED')
if os.path.exists(marker):
    print('Marcador EXTERNALLY-MANAGED presente: use sempre um ambiente virtual')
else:
    print('Marcador EXTERNALLY-MANAGED ausente: ainda assim, use sempre um ambiente virtual')
PY
else
  info "python3 não disponível: etapa ignorada"
fi

print
print "=== Pasta, identidade e disco ==="
case "$PWD" in
  "$HOME"/Desktop*|"$HOME"/Documents*|"$HOME/Library/Mobile Documents"*)
    warn "esta pasta pode ser sincronizada pelo iCloud; mantenha projetos em ~/projetos" ;;
esac
print "Usuário: $(id -un)  Grupos: $(id -Gn)"
df -h . | tail -n 1