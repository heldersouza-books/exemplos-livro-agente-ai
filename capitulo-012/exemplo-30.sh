cd ../cap09_agent_local
source .venv/bin/activate
python local_agent.py "Liste cada linha de app.log que contém ERROR. Cite cada evidência no formato arquivo:linha seguido do trecho exato entre aspas." > resposta.txt
cat resposta.txt
python ../cap11_contexto/check_citations.py resposta.txt --workspace workspace
python ../cap11_contexto/analyze_log.py