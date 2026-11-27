$env:AGENT_MAX_STEPS = "1"
python fw_agent.py "Leia o about.txt e resuma em uma frase."
$LASTEXITCODE
Remove-Item Env:AGENT_MAX_STEPS