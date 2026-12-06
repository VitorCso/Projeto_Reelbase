# Arquitetura do Reelbase

**Versão:** 0.5 (rascunho para revisão do grupo) · **Data:** 06/12/2026  
**Responsável:** Vítor Camargo da Silva Oliveira (Arquiteto / Tech Lead)  
**Base no código:** commit `542bca6` da `main`

O Reelbase tem o **front-end e o back-end separados**. O back-end é um projeto **Django** (pasta `src/`) que expõe uma API REST com o Django REST Framework, guarda os dados e é o único que fala com o banco e com a API do TMDB. O front-end é um projeto **React com Vite** (pasta `frontend/`) que roda no navegador e só conversa com o back-end pela API, em JSON. Localmente, cada integrante usa SQLite; em produção, o banco é **MySQL 8.4 LTS**, mantendo o MySQL escolhido na Fase 1. A proposta é publicar o back-end e o MySQL na **Railway** e o front-end na **Netlify**.

Neste documento, **implementado** indica algo que já existe no repositório e **planejado** indica algo previsto para a Fase 2.

---

## 1. Componentes e responsabilidades

![Diagrama de componentes](diagrama-componentes.png)

Fonte editável: [`diagrama-componentes.drawio`](diagrama-componentes.drawio) · Vetor: [`diagrama-componentes.svg`](diagrama-componentes.svg)

### Front-end (`frontend/`)

| Componente | Responsabilidade | Situação |
| --- | --- | --- |
| Páginas e componentes (React) | Telas de login, cadastro, busca, "Meu backlog", listas e relatório, responsivas para desktop e celular | Planejado |
| Cliente da API | Funções que chamam a API com `fetch`, enviam o token JWT no cabeçalho `Authorization: Bearer` e tratam os erros | Planejado |

### Back-end (`src/`)

| Componente | Onde fica | Responsabilidade | Situação |
| --- | --- | --- | --- |
| API REST | `src/backlog/views.py`, `urls.py` | Rotas JSON em `/api/`, só para usuário autenticado e só com os dados dele | Implementado (backlog, listas, exportação CSV) |
| App `contas` | `src/contas/` | Cadastro e login com token JWT (UC01, UC02) | Planejado |
| App `backlog` | `src/backlog/` | Modelos `Filme`, `ItemBacklog` e `Lista`, regras de negócio e relatório (`reports.py`) | Implementado |
| Django Admin | `/admin/` | Manutenção do catálogo de filmes e das listas pelo administrador (UC06, UC07) | Implementado |
| Módulo `tmdb` | `src/tmdb/` | Cliente HTTP da API do TMDB, com timeout e tratamento de falhas | Planejado |
| Configuração | `src/reelbase/` | `settings.py` (lê o `.env`), `urls.py` (rotas) e `wsgi.py` (entrada do servidor) | Implementado |

### Fora da aplicação

| Componente | Responsabilidade | Situação |
| --- | --- | --- |
| Banco de dados | SQLite local / MySQL 8.4 LTS em produção; guarda usuários, catálogo, backlog e listas | SQLite e MySQL implementados no `settings.py` (`DB_ENGINE`); publicação planejada |
| TMDB API v3 | Fonte dos dados de filmes (título, ano, sinopse, pôster) | Planejado |

**Quem conversa com quem:**

1. O usuário abre o front-end no navegador. O front-end não acessa o banco nem o TMDB: ele só chama a API do back-end, por HTTPS.
2. Cada chamada à API leva o token JWT do usuário. A API responde só com os dados desse usuário.
3. Só os apps `backlog` e `contas` acessam o banco, pelo ORM do Django.
4. Só o módulo `tmdb` acessa o TMDB. O token do TMDB fica no servidor e nunca chega ao navegador.
5. O administrador usa o Django Admin, que é servido pelo próprio back-end.
6. Terceiros podem usar a mesma API que o front-end usa.

---

## 2. Onde fica cada dado

Os dados ficam no banco do back-end. O TMDB é consultado na busca, e o filme escolhido é copiado para a tabela `backlog_filme` com o seu `tmdb_id`. O front-end não guarda dados no servidor; no navegador, ele guarda só o token de login.

| Dado | Tabela | Conteúdo | Origem |
| --- | --- | --- | --- |
| Usuários | `auth_user` | Nome de usuário, e-mail, senha em hash, se é administrador | Cadastro (UC01) |
| Catálogo de filmes | `backlog_filme` | Título, ano de lançamento, `tmdb_id` (único, opcional) | Admin ou importação do TMDB |
| Backlog | `backlog_itembacklog` | Usuário, filme, status, data da mudança de status, nota e comentário; um registro por usuário e filme | Usuário (UC15–UC23) |
| Listas | `backlog_lista` e `backlog_lista_filmes` | Nome da lista, dono e filmes da lista | Usuário (UC11–UC14) |
| Sessões do admin | `django_session` | Sessão de quem está logado no Django Admin | Login no admin |

**Ambientes:**

| Ambiente | Front-end | Back-end e banco | Quem vê os dados |
| --- | --- | --- | --- |
| Desenvolvimento (PC de cada integrante) | `npm run dev`, porta 5173 | `manage.py runserver`, porta 8000, com SQLite em `src/db.sqlite3` | Só quem está naquele PC |
| Produção | Netlify | Railway, com MySQL 8.4 LTS | Todos os usuários da aplicação publicada |

O arquivo `db.sqlite3` está no `.gitignore` e não vai para o GitHub. Para testar com o mesmo banco da produção, qualquer integrante pode rodar o back-end com MySQL local: basta instalar o `requirements-mysql.txt` e preencher `DB_ENGINE=mysql` e as variáveis `DB_` no `.env`.

---

## 3. Fluxos principais

### 3.1 Login (planejado)

1. O usuário preenche o formulário de login no front-end.
2. O front-end envia `POST /api/token/` com usuário e senha.
3. O back-end confere a senha e devolve dois tokens: o de acesso, de curta duração, e o de renovação.
4. O front-end guarda os tokens e passa a enviar o de acesso em cada chamada. Quando ele expira, o front-end pede outro em `POST /api/token/refresh/`.

### 3.2 Buscar um filme no TMDB e adicionar ao backlog (planejado)

```mermaid
sequenceDiagram
    actor U as Usuário
    participant F as Front-end (React)
    participant A as API Django
    participant T as Módulo tmdb
    participant TM as TMDB API v3
    participant DB as Banco

    U->>F: digita o título e busca
    F->>A: GET /api/filmes/buscar/?q=titulo (JWT)
    A->>T: buscar("titulo")
    T->>TM: GET /search/movie (token do servidor, timeout)
    TM-->>T: resultados em JSON
    T-->>A: lista de filmes
    A-->>F: JSON com título, ano, pôster e tmdb_id
    F-->>U: mostra os resultados
    U->>F: escolhe o filme e o status
    F->>A: POST /api/backlog/ (tmdb_id, status, JWT)
    A->>DB: busca o Filme pelo tmdb_id; cria se não existir
    A->>DB: cria o ItemBacklog (usuário + filme, único)
    A-->>F: 201 Created
    F-->>U: atualiza "Meu backlog"
```

1. O front-end envia a busca para a API do back-end.
2. O back-end chama o TMDB com o token do servidor e um tempo limite, e devolve os resultados ao front-end em JSON.
3. Ao escolher um filme, o front-end envia o `tmdb_id` para a API. O back-end procura o filme no banco: se ainda não existe, cria; se já existe, reaproveita. Assim, dois usuários que adicionam o mesmo filme compartilham um único registro em `backlog_filme`.
4. O back-end cria o item do backlog. A regra de unicidade usuário + filme impede duplicatas.

**Se o TMDB falhar** (tempo esgotado, sem conexão, limite de requisições HTTP 429 ou resposta inválida), a API devolve um erro claro, o front-end mostra uma mensagem e o backlog continua funcionando com os filmes que já estão no banco.

### 3.3 Alterar status, nota ou comentário (implementado na API)

1. O front-end envia `PATCH /api/backlog/{id}/` com o token.
2. A API busca o item **só entre os itens desse usuário**; um item de outra conta responde 404.
3. O serializer valida os dados e o modelo grava a data quando o status muda. Limpar o status mantém a nota e o comentário (UC17).

### 3.4 Relatório (exportação implementada)

1. A função `get_report_data` (`reports.py`) calcula os totais por status, a média das notas e o número de comentários, só com os dados do usuário.
2. `GET /api/relatorios/exportar/` devolve esses dados em CSV (implementado).
3. Uma rota de resumo em JSON, planejada, vai usar a mesma função. O front-end monta a tela do relatório a partir dela, então tela, JSON e CSV mostram os mesmos números.

---

## 4. Implantação

![Diagrama de implantação](diagrama-implantacao.png)

Fonte editável: [`diagrama-implantacao.drawio`](diagrama-implantacao.drawio) · Vetor: [`diagrama-implantacao.svg`](diagrama-implantacao.svg)

| Peça | Função |
| --- | --- |
| Netlify (proposta) | Hospeda o front-end: faz o build da pasta `frontend/` (`npm run build`) a cada push na `main` e entrega os arquivos estáticos por CDN, com HTTPS |
| Railway (proposta) | Hospeda o back-end e o banco: roda o Django a partir da pasta `src/`, com deploy automático a cada push na `main` e HTTPS |
| Gunicorn + Django | Servidor WSGI que roda a API e o admin (`reelbase.wsgi`) |
| WhiteNoise | Entrega os arquivos estáticos do Django Admin |
| django-cors-headers | Libera só o domínio da Netlify para chamar a API pelo navegador (CORS) |
| MySQL 8.4 LTS (Railway) | Serviço de banco no mesmo projeto Railway; os dados de conexão do serviço vão para as variáveis `DB_` do back-end. Conferir que a versão é a 8.4, a mesma usada nos testes do grupo |
| Variáveis de ambiente | Configuradas nos painéis da Railway e da Netlify, nunca no Git |
| GitHub (`main`) | Fonte dos dois deploys: só código revisado em pull request vai para produção |

**Configuração do back-end em produção:** `DEBUG=False`, `ALLOWED_HOSTS` com o domínio da Railway, `CORS_ALLOWED_ORIGINS` só com o domínio da Netlify, `SECRET_KEY` própria do servidor, `DB_ENGINE=mysql` com `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` e `DB_PORT` do MySQL da Railway, e o `TMDB_READ_ACCESS_TOKEN` só no servidor. O `settings.py` atual já lê essas variáveis `DB_`.

**Configuração do front-end:** a variável `VITE_API_URL`, com o endereço da API na Railway, entra no build. Ela não é segredo, porque fica visível no navegador. Por isso nenhum token ou senha vai para o front-end.

**Rotas do front-end na Netlify:** como o React controla as rotas no navegador, a Netlify precisa de uma regra de redirecionamento que mande toda rota para o `index.html` (arquivo `frontend/public/_redirects` com `/* /index.html 200`).

**Plano e custo:** o plano gratuito da Railway dá US$ 1 de uso por mês e coloca os serviços para dormir quando ficam ociosos; o plano Hobby custa US$ 5 por mês, com US$ 5 de uso incluídos, e mantém o serviço sempre ligado. No plano gratuito, a primeira chamada depois de um tempo parado demora mais. Para a apresentação, o grupo precisa decidir entre o Hobby ou acessar a aplicação alguns minutos antes.

---

## 5. Decisões de arquitetura

| # | Decisão | Motivo | Alternativa considerada |
| --- | --- | --- | --- |
| DA-1 | Front-end (React + Vite) e back-end (Django + DRF) separados | Separa as responsabilidades do grupo (front com o Raphael, back com o Luís), deixa cada parte ser desenvolvida e publicada de forma independente e faz o próprio front-end ser o primeiro cliente da API REST, que também é avaliada | Monólito com Django Templates: mais simples, mas mistura front e back no mesmo código |
| DA-2 | Login por token JWT (djangorestframework-simplejwt) | Front e back ficam em domínios diferentes; o token funciona entre domínios e também serve para terceiros | Sessão do Django: exige cookies entre domínios e é mais difícil de configurar com CORS |
| DA-3 | MySQL 8.4 LTS em produção e SQLite no desenvolvimento | O MySQL é o banco definido na Fase 1 (DER e modelo lógico) e o grupo já testou o projeto com a versão 8.4. Ela é a versão de suporte longo (LTS) atual: o MySQL 8.0 chegou ao fim do suporte em abril de 2026, e o Django 5.2 aceita MySQL 8.0.11 ou mais novo; SQLite não exige instalação no PC de cada integrante. O `settings.py` escolhe o banco pela variável `DB_ENGINE` | PostgreSQL: descartado para manter a coerência com o DER e com o que o grupo já testou |
| DA-4 | O TMDB é chamado só pelo back-end | Protege o token e permite tratar falhas e limites num único lugar | Chamar o TMDB direto do front-end (expõe o token no navegador) |
| DA-5 | Filme do TMDB copiado para o banco, identificado pelo `tmdb_id` | O backlog e o relatório continuam funcionando sem o TMDB; o `tmdb_id` único evita duplicatas | Consultar o TMDB a cada exibição (mais lento e dependente do serviço) |
| DA-6 | Front-end na Netlify e back-end na Railway | A Netlify hospeda sites estáticos com CDN e HTTPS; a Railway roda Django e oferece MySQL no mesmo projeto, ambos com deploy a partir do GitHub | Tudo na Railway (também possível) e Render (o banco gratuito é PostgreSQL e expira em 30 dias; o serviço gratuito dorme após 15 minutos sem acesso) |

---

## 6. Requisitos não funcionais atendidos pela arquitetura

| Requisito (README) | Como a arquitetura atende |
| --- | --- |
| Desempenho: resposta em até 2 segundos | Front-end entregue por CDN, tempo limite nas chamadas ao TMDB e dados de filmes salvos no banco local |
| Segurança | Senha em hash pelo Django, token JWT com validade curta, CORS liberado só para o domínio da Netlify, segredos em variáveis de ambiente, HTTPS nos dois serviços, cada consulta filtrada pelo usuário do token |
| Usabilidade | Front-end responsivo para desktop e celular |
| Disponibilidade | Falha do TMDB vira mensagem na tela; o resto do sistema segue funcionando |

---

## 7. Pendências

**Decisões que o grupo precisa confirmar:**

- [ ] React + Vite no front-end, ou outra opção (ex.: Vue, ou HTML/CSS/JS puro consumindo a API).
- [ ] Netlify para o front-end e Railway para o back-end (DA-6), e o plano da Railway: gratuito ou Hobby.
- [ ] Se o cadastro manual de filmes pelo admin continua junto com a importação do TMDB.

**Artefatos e código que mudam com estas decisões:**

- [ ] README, seções 4 e 5 (o front-end deixa de ser Django Templates e o banco passa de MySQL 8.0 para 8.4 LTS), seção 6 (nova pasta `frontend/`) e seção 8 (como rodar o front-end).
- [ ] `der.pdf` e modelo lógico: trocar "MySQL 8.0" por "MySQL 8.4 LTS".
- [ ] Back-end: acrescentar `djangorestframework-simplejwt`, `django-cors-headers`, `gunicorn` e `whitenoise`. O driver do MySQL (`mysqlclient`) já está no `requirements-mysql.txt`.
- [ ] Criar a pasta `frontend/` com o projeto React + Vite.
- [ ] A tarefa de login muda: em vez de telas do Django, o back-end oferece as rotas de cadastro e de token JWT, e as telas ficam no front-end.

---

## 8. Referências

- Django Software Foundation. *Deploying Django*. https://docs.djangoproject.com/en/5.2/howto/deployment/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- *Simple JWT* (djangorestframework-simplejwt). https://django-rest-framework-simplejwt.readthedocs.io/
- *django-cors-headers*. https://github.com/adamchainz/django-cors-headers
- Vite. *Guide*. https://vite.dev/guide/
- Netlify. *Redirects and rewrites*. https://docs.netlify.com/routing/redirects/
- Railway. *Pricing Plans*. https://docs.railway.com/pricing/plans
- Railway. *Free Plan*. https://docs.railway.com/pricing/free-plan
- Render. *Deploy for Free*. https://render.com/docs/free
- TMDB. *API — Developer documentation*. https://developer.themoviedb.org/
- Django Software Foundation. *Databases: MySQL notes*. https://docs.djangoproject.com/en/5.2/ref/databases/#mysql-notes
- Oracle. *MySQL 8.0 Release Notes* (fim do suporte em abril de 2026). https://dev.mysql.com/doc/relnotes/mysql/8.0/en/
