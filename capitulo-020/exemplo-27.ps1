$task = "AgentDaily"
$script = "$PWD\run_daily.bat"
schtasks /Create /SC DAILY /ST 08:00 /TN $task /TR "`"$script`"" /RL HIGHEST /F
schtasks /Query /TN $task /V /FO LIST
schtasks /Run /TN $task
schtasks /Query /TN $task /V /FO LIST | Select-String "Last Result"
schtasks /Delete /TN $task /F