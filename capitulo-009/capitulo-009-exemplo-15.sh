# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-009/capitulo-009-exemplo-15.sh
echo "# tampered" >> test_calc.py
touch notes.txt
echo 'api_key = "abcdef1234567890xyz"' >> calc.py
python check_diff.py --allow calc.py
echo $?