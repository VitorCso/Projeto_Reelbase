# Arquitetura do Reelbase

**Versão:** 0.7 (rascunho para revisão do grupo) · **Data:** 07/12/2026  
**Responsável:** Vítor Camargo da Silva Oliveira (Arquiteto / Tech Lead)  
**Base no código:** commit `c229d23` da `main` (com o deploy na Railway)

O Reelbase é feito **inteiramente em Django**, com o **front-end e o back-end separados em pastas** dentro do mesmo projeto. O front-end fica em `src/frontend/` (templates HTML e CSS) e o back-end em `src/backend/` (configuração, apps, regras de negócio e API REST). Os dois rodam juntos, num único processo e num único deploy na **Railway**, com banco **MySQL em produção**. Localmente, cada integrante usa SQLite. A versão efetiva do MySQL no Railway ainda precisa ser confirmada com `SELECT VERSION()`.

Neste documento, **implementado** indica algo que já existe no repositório e **planejado** indica algo previsto para a Fase 2.

---

## 1. Componentes e responsabilidades

![Diagrama de componentes](diagrama-componentes.png)

Fonte editável: [`diagrama-componentes.drawio`](diagrama-componentes.drawio) · Vetor: [`diagrama-componentes.svg`](diagrama-componentes.svg)

### Front-end (`src/frontend/`)

| Componente | Onde fica | Responsabilidade | Situação |
| --- | --- | --- | --- |
| Templates HTML | `templates/` | Páginas em Django Templates: `base.html`, `inicio.html`, catálogo, detalhe do filme, novo filme, relatório, cadastro e login | Implementado |
| Arquivos estáticos | `static/reelbase.css` | Estilo das páginas, responsivo | Implementado |

### Back-end (`src/backend/`)

| Componente | Onde fica | Responsabilidade | Situação |
| --- | --- | --- | --- |
| Configuração | `reelbase/` | `settings.py` (lê o `.env` e as variáveis da Railway), `urls.py` (rotas), `wsgi.py` (entrada do Gunicorn) e `media.py` (entrega dos pôsteres em produção) | Implementado |
| Views de página | `backlog/paginas.py`, `contas/views.py` | Recebem as requisições das páginas, consultam os modelos e renderizam os templates do front-end. "Novo filme" é só para administrador | Implementado |
| App `contas` | `contas/` | Cadastro, login por e-mail (`EmailBackend`, e-mail único) e logout, com a sessão do Django (UC01, UC02) | Implementado |
| App `backlog` | `backlog/` | Modelos `Filme` (com pôster, sinopse, duração e gêneros), `TipoCategoria`, `Categoria`, `Lista` e `ItemBacklog`; regras de negócio e relatório (`reports.py`) | Implementado |
| API REST | `backlog/views.py`, `backlog/urls.py` | Rotas JSON em `/api/` com o Django REST Framework, só para usuário autenticado e só com os dados dele | Implementado (backlog, listas, exportação CSV) |
| Django Admin | `/admin/` | Manutenção do catálogo, das categorias e das listas pelo administrador | Implementado |
| Módulo `tmdb` | `tmdb/` | Cliente HTTP da API do TMDB, com timeout e tratamento de falhas | Planejado |

### Fora da aplicação

| Componente | Responsabilidade | Situação |
| --- | --- | --- |
| Banco de dados | SQLite local / MySQL em produção; guarda usuários, catálogo, backlog e listas | Implementado (o `settings.py` escolhe pela variável `DB_ENGINE`); versão Railway a confirmar |
| Pôsteres enviados | Imagens dos filmes, na pasta indicada por `MEDIA_ROOT` | Implementado |
| TMDB API v3 | Fonte dos dados de filmes (título, ano, sinopse, pôster) | Planejado |

**Quem conversa com quem:**

1. O navegador pede uma página; a view do back-end consulta os modelos e renderiza o template do front-end, que volta como HTML pronto.
2. As views de página, a API e o admin usam o app `backlog`; nenhum deles acessa o banco por conta própria.
3. Só os apps `backlog` e `contas` acessam o banco, pelo ORM do Django.
4. Terceiros usam a API REST em JSON, com as mesmas regras de acesso.
5. Só o módulo `tmdb` vai acessar o TMDB. O token fica no servidor e nunca chega ao navegador.

---

## 2. Onde fica cada dado

| Dado | Onde | Conteúdo | Origem |
| --- | --- | --- | --- |
| Usuários | `auth_user` e `contas_emailcadastro` | Nome de usuário, senha em hash, e-mail único | Cadastro (UC01) |
| Sessões | `django_session` | Sessão de quem está logado | Login (UC02) |
| Catálogo | `backlog_filme`, `backlog_categoria`, `backlog_tipocategoria` | Título, ano, sinopse, duração, pôster, gêneros, `tmdb_id` (único, opcional) | Admin, página "Novo filme" ou importação do TMDB |
| Backlog | `backlog_itembacklog` | Usuário, filme, status, data da mudança de status, nota e comentário; um registro por usuário e filme | Usuário (UC15–UC23) |
| Listas | `backlog_lista` e `backlog_lista_filmes` | Nome da lista, dono e filmes da lista | Usuário (UC11–UC14) |
| Pôsteres | Pasta `media/posteres/` (`MEDIA_ROOT`) | Arquivos de imagem; o banco guarda só o caminho | Cadastro de filme |

**Ambientes:**

| Ambiente | Como roda | Banco | Quem vê os dados |
| --- | --- | --- | --- |
| Desenvolvimento (PC de cada integrante) | `python src/backend/manage.py runserver` | SQLite (`src/db.sqlite3`) ou MySQL local | Só quem está naquele PC |
| Produção | Contêiner Docker na Railway | MySQL da Railway, versão a confirmar | Todos os usuários da aplicação publicada |

O arquivo `db.sqlite3` e a pasta `media/` estão fora do Git.

---

## 3. Fluxos principais

### 3.1 Cadastro e login (implementado)

1. O usuário abre `/conta/cadastro/`, informa nome, e-mail e senha, e o Django valida a senha e grava o e-mail como único.
2. Em `/conta/entrar/`, o usuário entra com o e-mail e a senha; o `EmailBackend` confere a senha e o Django cria a sessão.
3. Páginas como o catálogo e o relatório exigem login; sem sessão, o Django redireciona para a tela de login.

### 3.2 Buscar um filme no TMDB e adicionar ao backlog (planejado)

```mermaid
sequenceDiagram
    actor U as Usuário
    participant V as View de página (back-end)
    participant T as Módulo tmdb
    participant TM as TMDB API v3
    participant DB as Banco

    U->>V: busca um título (formulário HTML)
    V->>T: buscar("titulo")
    T->>TM: GET /search/movie (token do servidor, timeout)
    TM-->>T: resultados em JSON
    T-->>V: lista de filmes
    V-->>U: página com os resultados (template)
    U->>V: escolhe o filme e o status
    V->>DB: busca o Filme pelo tmdb_id; cria se não existir
    V->>DB: cria o ItemBacklog (usuário + filme, único)
    V-->>U: redireciona para o backlog
```

1. O back-end chama o TMDB com o token do servidor e um tempo limite, e mostra os resultados numa página.
2. Ao escolher um filme, o back-end procura o `tmdb_id` no banco: se ainda não existe, cria; se já existe, reaproveita. Dois usuários que adicionam o mesmo filme compartilham um único registro em `backlog_filme`.
3. A regra de unicidade usuário + filme impede duplicatas no backlog.

**Se o TMDB falhar** (tempo esgotado, sem conexão, limite HTTP 429 ou resposta inválida), a página mostra uma mensagem e o catálogo local continua funcionando.

### 3.3 Alterar status, nota ou comentário pela API (implementado)

1. O cliente autenticado envia `PATCH /api/backlog/{id}/`.
2. A API busca o item **só entre os itens desse usuário**; um item de outra conta responde 404.
3. O modelo grava a data quando o status muda. Limpar o status mantém a nota e o comentário (UC17).

### 3.4 Relatório (implementado)

1. A função `get_report_data` (`reports.py`) calcula os totais por status, a média das notas e o número de comentários, só com os dados do usuário.
2. A página `/relatorio/` mostra esses números, e `GET /api/relatorios/exportar/` devolve os mesmos dados em CSV.

---

## 4. Implantação

![Diagrama de implantação](diagrama-implantacao.png)

Fonte editável: [`diagrama-implantacao.drawio`](diagrama-implantacao.drawio) · Vetor: [`diagrama-implantacao.svg`](diagrama-implantacao.svg)

| Peça | Função |
| --- | --- |
| GitHub (`main`) | Fonte do deploy: só código revisado em pull request vai para produção |
| `Dockerfile` | Monta a imagem com `python:3.12-slim`, instala o driver do MySQL e o `requirements-railway.txt`, roda o `collectstatic` e inicia o Gunicorn na porta `$PORT` |
| HTTPS da Railway | Domínio público com certificado; o Django lê `RAILWAY_PUBLIC_DOMAIN` e o acrescenta a `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` |
| Serviço web | Contêiner com Gunicorn + Django, servindo as páginas do front-end, a API e o admin |
| WhiteNoise | Entrega os arquivos estáticos (CSS e admin) quando `DEBUG` está desligado |
| MySQL (versão a confirmar) | Serviço de banco no mesmo projeto Railway, ligado ao serviço web pelas variáveis `DB_` |
| Volume para pôsteres | A confirmar: sem um volume apontado por `MEDIA_ROOT`, os pôsteres enviados se perdem a cada novo deploy |

**Segurança em produção (já no `settings.py`):** na Railway o `DEBUG` fica desligado por padrão, a `SECRET_KEY` é obrigatória, todo acesso é redirecionado para HTTPS, os cookies de sessão e CSRF só trafegam por HTTPS e o HSTS está ativo.

**Variáveis do serviço web:** `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `MEDIA_ROOT` e `TMDB_READ_ACCESS_TOKEN`.

**Plano e custo:** o plano gratuito da Railway dá US$ 1 de uso por mês e coloca os serviços para dormir quando ficam ociosos; o plano Hobby custa US$ 5 por mês, com US$ 5 de uso incluídos, e mantém o serviço sempre ligado. Para a apresentação, o grupo precisa decidir entre o Hobby ou acessar a aplicação alguns minutos antes.

---

## 5. Decisões de arquitetura

| # | Decisão | Motivo | Alternativa considerada |
| --- | --- | --- | --- |
| DA-1 | Front-end (`src/frontend/`) e back-end (`src/backend/`) separados em pastas, no mesmo projeto Django | Separa as responsabilidades (telas com o Raphael, regras e banco com o Luís) sem criar um segundo projeto; mantém um só deploy e o login por sessão | Front-end separado em React na Netlify: descartado, porque traria CORS, tokens JWT e dois deploys |
| DA-2 | Login por e-mail com a sessão do Django | As páginas e o back-end estão no mesmo domínio, então a sessão funciona sem configuração extra; o e-mail é único (UC01) | Token JWT: necessário só se o front-end ficasse em outro domínio |
| DA-3 | MySQL em produção e SQLite no desenvolvimento | MySQL é o banco definido na Fase 1; o alvo 8.4 LTS foi usado em testes do grupo, mas a versão efetiva do serviço Railway ainda deve ser confirmada com `SELECT VERSION()` | PostgreSQL: descartado para manter a coerência com o DER e com o que já foi testado |
| DA-4 | O TMDB é chamado só pelo back-end | Protege o token e permite tratar falhas e limites num único lugar | Chamar o TMDB pelo navegador (expõe o token) |
| DA-5 | Filme do TMDB copiado para o banco, identificado pelo `tmdb_id` | O backlog e o relatório continuam funcionando sem o TMDB; o `tmdb_id` único evita duplicatas | Consultar o TMDB a cada exibição |
| DA-6 | Deploy na Railway com Dockerfile | Roda Django e MySQL no mesmo projeto, faz deploy a partir do GitHub e dá HTTPS; o Dockerfile deixa o ambiente igual em qualquer máquina | Netlify (não roda Django) e Render (o banco gratuito é PostgreSQL e expira em 30 dias) |
| DA-7 | API REST com Django REST Framework | Reaproveita os modelos e as permissões do Django e atende terceiros em JSON | Views que devolvem JSON à mão |

---

## 6. Requisitos não funcionais atendidos pela arquitetura

| Requisito (README) | Como a arquitetura atende |
| --- | --- |
| Desempenho: resposta em até 2 segundos | Páginas renderizadas no servidor, estáticos pelo WhiteNoise, tempo limite planejado nas chamadas ao TMDB |
| Segurança | Senha em hash e validada pelo Django, sessão e CSRF só por HTTPS, HSTS, `SECRET_KEY` obrigatória em produção, segredos em variáveis de ambiente, cada consulta filtrada pelo usuário logado |
| Usabilidade | Templates e CSS responsivos para desktop e celular |
| Disponibilidade | Falha do TMDB vira mensagem na tela; o catálogo local segue funcionando |

---

## 7. Pendências

**Decisões e configurações para o grupo confirmar:**

- [ ] Volume da Railway para os pôsteres (`MEDIA_ROOT`), para as imagens não sumirem a cada deploy.
- [ ] Plano da Railway na apresentação: gratuito ou Hobby.
- [x] Se o cadastro manual de filmes continua junto com a importação do TMDB: os dois fluxos continuam.
- [x] Registrar no README a URL pública da Railway.

**Artefatos que precisam acompanhar o código:**

- [x] README, seções 4, 6 e 8 atualizadas para as pastas `src/frontend/` e `src/backend/`, `Dockerfile`, `requirements-railway.txt` e o `manage.py` em `src/backend/`.
- [ ] Confirmar a versão efetiva do MySQL no Railway com `SELECT VERSION()` e registrar o resultado no README/DER.
- [x] Implementar o módulo `tmdb` e a busca (seção 8).

---

## 8. Alterações registradas na Fase 2

As mudanças abaixo aconteceram no código depois da versão 0.6 deste documento. Elas não mudam as camadas descritas na seção 1; ampliam o que cada uma faz.

| Data | Alteração | Onde está | Efeito na arquitetura |
| --- | --- | --- | --- |
| 06/12/2026 | Integração com o TMDB implementada (busca em `/search/movie`, detalhes em `/movie/{id}`, timeout e tratamento de 401/403/404/429, rede e JSON inválido) | `src/backend/tmdb/client.py`, `backlog/descobrir.py` | O fluxo 3.2 passa de planejado a implementado: a tela Descobrir busca no TMDB e importa o filme para o catálogo |
| 06/12/2026 | Interface redesenhada com Bootstrap 5.3.3 e fontes Archivo e IBM Plex Sans carregados por CDN | `src/frontend/templates/base.html`, `src/frontend/static/reelbase.css` | O navegador passa a depender do jsDelivr e do Google Fonts para estilos e fontes; o servidor não muda |
| 07/12/2026 | API REST v1 em `/api/v1/` com catálogo público, token (`rest_framework.authtoken`), paginação, limites de requisição e documentação OpenAPI (drf-spectacular) em `/api/docs/` | `src/backend/backlog/api_v1.py`, `urls_v1.py`, `reelbase/settings.py` | A API ganha acesso para terceiros sem sessão; nova tabela de tokens no MySQL. As rotas sem versão continuam ativas |
| 07/12/2026 | Migrations e dados de demonstração executados na inicialização do contêiner | `Dockerfile`, `backlog/management/commands/popular_demo.py` | O deploy aplica o esquema do banco sozinho; com `DEMO_PASSWORD`, recria as contas e os dados de demonstração |
| 07/12/2026 | Páginas de erro 404 e 500 próprias e HSTS de um ano em produção | `src/frontend/templates/404.html`, `500.html`, `reelbase/settings.py` | Sem impacto nas camadas; melhora a operação em produção |

---

## 9. Referências

- Django Software Foundation. *Deploying Django*. https://docs.djangoproject.com/en/5.2/howto/deployment/
- Django Software Foundation. *Databases: MySQL notes*. https://docs.djangoproject.com/en/5.2/ref/databases/#mysql-notes
- Oracle. *MySQL 8.0 Release Notes* (fim do suporte em abril de 2026). https://dev.mysql.com/doc/relnotes/mysql/8.0/en/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- WhiteNoise. *Documentation*. https://whitenoise.readthedocs.io/
- Railway. *Pricing Plans*. https://docs.railway.com/pricing/plans
- Railway. *Free Plan*. https://docs.railway.com/pricing/free-plan
- Render. *Deploy for Free*. https://render.com/docs/free
- TMDB. *API — Developer documentation*. https://developer.themoviedb.org/
- drf-spectacular. *Documentation*. https://drf-spectacular.readthedocs.io/
