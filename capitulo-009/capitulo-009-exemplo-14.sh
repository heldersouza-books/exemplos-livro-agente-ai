echo "# tampered" >> test_calc.py
touch notes.txt
echo 'api_key = "abcdef1234567890xyz"' >> calc.py
python check_diff.py --allow calc.py
echo $?