deactivate
rm -rf .venv   # confirme com 'pwd' que está em cap21_continuar
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.lock