# Reelbase — Diagrama Entidade-Relacionamento e Modelo Lógico de Dados

**Documento-base:** `Reelbase_DER_Modelo_Logico.pdf`  
**Escopo:** modelos de contas e domínio do Reelbase  
**Banco de produção:** MySQL 8 (versão exata ainda depende de `SELECT VERSION()` no Railway)  
**Desenvolvimento e testes:** SQLite  
**Revisão:** modelos, formulários, serializadores e migrações `0001`–`0007` da branch `feat/concluir-pendencias`.

## 1. Contexto e objetivo

O Reelbase é uma aplicação Django de catálogo e backlog de filmes. Cada usuário pode manter listas pessoais, acompanhar filmes com os status **Quero assistir**, **Assistido** e **Abandonado**, registrar nota e comentário e baixar um relatório calculado a partir do backlog. A integração TMDB usa `tmdb_id` para evitar duplicidade e mantém o cadastro manual disponível.

## 2. Modelo conceitual

Entidades: Usuário, E-mail de cadastro, Filme, Tipo de categoria, Categoria, Lista e ItemBacklog. Os relacionamentos permanecem os do DER conceitual da Fase 1: usuário possui listas e itens; lista e filme formam uma relação N:N; filme e categoria formam uma relação N:N; categoria pertence a um tipo; e-mail de cadastro é opcional e único por usuário.

Diagrama editável: [der.drawio](./der.drawio).  
Exportação de apoio: [der-atualizado.svg](./der-atualizado.svg).

## 3. Modelo lógico para MySQL 8

| Entidade | Tabela | Observações |
|---|---|---|
| Usuário | `auth_user` | Modelo padrão do Django. |
| E-mail de cadastro | `contas_emailcadastro` | `usuario_id` único. |
| Filme | `backlog_filme` | `tmdb_id` e `chave_cadastro` únicos quando preenchidos; `poster_tmdb` guarda a URL do pôster externo. |
| Categoria | `backlog_categoria` | Única por `(tipo_id, nome)`. |
| Tipo de categoria | `backlog_tipocategoria` | `nome` único. |
| Lista | `backlog_lista` | `nome` de até 60 caracteres, `descricao` de até 300; única por `(usuario_id, nome)`. |
| Lista–Filme | `backlog_lista_filmes` | Associação N:N única por `(lista_id, filme_id)`. |
| Filme–Categoria | `backlog_filme_generos` | Associação N:N única por `(filme_id, categoria_id)`. |
| ItemBacklog | `backlog_itembacklog` | Único por `(usuario_id, filme_id)`; status, nota, comentário e datas do comentário. |

## 4. Dicionário de dados atualizado

### 4.1 Filme

`titulo VARCHAR(255) NOT NULL`; `ano_lancamento SMALLINT UNSIGNED NULL`; `tmdb_id BIGINT UNSIGNED NULL UNIQUE`; `sinopse TEXT NOT NULL`; `duracao SMALLINT UNSIGNED NULL`; `poster VARCHAR(100) NOT NULL`; `poster_tmdb VARCHAR(300) NOT NULL DEFAULT ''`; `chave_cadastro VARCHAR(64) NULL UNIQUE`.

`poster` é o caminho do arquivo enviado, normalmente em `media/posteres/`; `poster_tmdb` é a URL do pôster retornada pelo TMDB. O campo externo é opcional e não substitui o cadastro manual.

### 4.2 Lista

`usuario_id INT NOT NULL FK auth_user.id`; `nome VARCHAR(60) NOT NULL`; `descricao VARCHAR(300) NOT NULL DEFAULT ''`; `UNIQUE(usuario_id, nome)`. A restrição de nome é por usuário, não global.

### 4.3 ItemBacklog

`usuario_id INT NOT NULL FK auth_user.id`; `filme_id BIGINT NOT NULL FK backlog_filme.id`; `status VARCHAR(20) NULL`; `status_atualizado_em DATETIME(6) NULL`; `nota SMALLINT UNSIGNED NULL`; `comentario TEXT NOT NULL DEFAULT ''`; `comentado_em DATETIME(6) NULL`; `comentario_editado_em DATETIME(6) NULL`; `UNIQUE(usuario_id, filme_id)`.

## 5. Restrições e onde são aplicadas

### 5.1 Banco de dados

- Chaves primárias e estrangeiras são criadas pelas migrações do Django.
- Unicidades: usuário, e-mail, tipo, TMDB, chave de cadastro, lista por usuário, item por usuário/filme e tabelas associativas.
- `ItemBacklog` possui `CheckConstraint` para permitir nota nula ou nota entre 1 e 5.
- `nota`, `status`, `status_atualizado_em`, `tmdb_id`, `ano_lancamento`, `duracao` e `chave_cadastro` admitem nulo conforme o modelo.

### 5.2 Aplicação Django

- `0004_regras_nota_comentario`: `MinValueValidator(1)`, `MaxValueValidator(5)`, `MaxLengthValidator(1000)` e `CheckConstraint` da nota.
- `0005_listas_nome_descricao`: nome da lista reduzido para 60 caracteres e descrição adicionada com limite de 300.
- `0006_poster_tmdb`: URL opcional do pôster externo, com até 300 caracteres.
- `0007_datas_do_comentario`: `comentado_em` e `comentario_editado_em`, com preenchimento dos comentários antigos.
- Formulários e serializadores também validam entrada, status e escopo do usuário autenticado.
- Relatório e CSV são calculados a partir dos itens do backlog; não existe tabela de relatório.

## 6. Revisão do código consultada

- `src/backend/backlog/models.py`
- `src/backend/backlog/forms.py`
- `src/backend/backlog/serializers.py`
- `src/backend/backlog/migrations/0004_regras_nota_comentario.py`
- `src/backend/backlog/migrations/0005_listas_nome_descricao.py`
- `src/backend/backlog/migrations/0006_poster_tmdb.py`
- `src/backend/backlog/migrations/0007_datas_do_comentario.py`
- `src/backend/backlog/reports.py`
- `src/backend/tmdb/client.py`

O PDF atualizado é `Reelbase_DER_Modelo_Logico_atualizado.pdf`. O PDF-base foi preservado como `Reelbase_DER_Modelo_Logico_original.pdf`.
