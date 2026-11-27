Add-Content test_calc.py "# tampered"
New-Item notes.txt -ItemType File | Out-Null
Add-Content calc.py 'api_key = "abcdef1234567890xyz"'
python check_diff.py --allow calc.py
$LASTEXITCODE