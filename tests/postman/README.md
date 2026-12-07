# Coleção Postman da API v1

`reelbase-api-v1.postman_collection.json` tem 32 requisições e 58 verificações cobrindo autenticação, catálogo, backlog, listas, relatório e erros esperados. A documentação interativa da mesma API fica em `/api/docs/`.

## Rodar no Postman

1. **Import** → selecione o arquivo da coleção.
2. Na aba **Variables** da coleção, preencha `password` com a senha da conta de demonstração (`username` já vem como `demo_ana`). Para testar localmente, troque `base_url` para `http://127.0.0.1:8000`.
3. Clique em **Run collection** e mantenha a ordem das pastas: a pasta 1 obtém o token e as seguintes reaproveitam os ids salvos.

## Rodar pelo terminal

```bash
npx newman run tests/postman/reelbase-api-v1.postman_collection.json --env-var "password=<senha>"
```

## Observações

- A coleção cria um item de backlog e vincula um filme a uma lista; a pasta 6 desfaz essas mudanças, então ela pode rodar várias vezes.
- Ela espera os dados do comando `popular_demo` (o filme "Matrix" fora do backlog da `demo_ana` e a lista "Favoritos").
- A senha nunca fica salva no arquivo. Não exporte a coleção com o valor preenchido.
