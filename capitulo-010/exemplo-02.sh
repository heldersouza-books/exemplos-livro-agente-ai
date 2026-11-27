mkdir -p ~/projetos && cd ~/projetos
mkdir cap09_agent_local && cd cap09_agent_local
python3 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install -r requirements.txt