# Testes e evidências

| Arquivo | O que é |
| --- | --- |
| `../src/backend/*/tests*.py` | Testes automatizados do Django (contas, catálogo, backlog, listas, notas e comentários, TMDB, API v1, demonstração e páginas de erro) |
| [`evidencias/testes-automatizados.txt`](evidencias/testes-automatizados.txt) | Saída completa da última execução dos testes automatizados |
| [`evidencias/cobertura.txt`](evidencias/cobertura.txt) | Relatório de cobertura (coverage.py) |
| [`postman/`](postman/) | Coleção Postman da API v1 e instruções |
| [`evidencias/postman-local.txt`](evidencias/postman-local.txt) | Execução da coleção com Newman no ambiente local |
| [`roteiro-manual.md`](roteiro-manual.md) | Roteiro de teste manual dos casos de uso, executado no site publicado |

Para repetir os testes automatizados:

```bash
python src/backend/manage.py test --noinput
```

Para medir a cobertura (o `coverage` não faz parte das dependências do projeto):

```bash
python -m pip install coverage
cd src/backend
coverage run --source=backlog,contas,tmdb,reelbase --omit="*/migrations/*,*/tests*" manage.py test --noinput
coverage report
```
