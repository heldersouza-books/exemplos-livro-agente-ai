$env:AGENT_DRY_RUN = "1"
python agent.py "Resuma o about.txt e salve como nota chamada teste-simulado."
Remove-Item Env:AGENT_DRY_RUN