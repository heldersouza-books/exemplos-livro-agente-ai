cp ../cap01_toy_agent/toy_agent.py .
python3 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.prefix)"
python toy_agent.py