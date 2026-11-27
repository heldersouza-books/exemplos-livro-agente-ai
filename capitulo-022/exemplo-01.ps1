mkdir cap21_continuar
cd cap21_continuar
Copy-Item ..\cap20_projetos\*.py, ..\cap20_projetos\*.json, ..\cap20_projetos\requirements.txt, ..\cap20_projetos\.gitignore, ..\cap20_projetos\run_fileorg.bat, ..\cap20_projetos\agent-logtriage.*, ..\cap20_projetos\com.exemplo.agent.rag.plist .
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt