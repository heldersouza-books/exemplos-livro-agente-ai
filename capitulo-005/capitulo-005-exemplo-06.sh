# GitHub: https://github.com/heldersouza-books/exemplos-livro-agente-ai/blob/main/capitulo-005/capitulo-005-exemplo-06.sh
ip route show | grep -i default | awk '{ print $3 }'