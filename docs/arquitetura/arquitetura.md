# Arquitetura do Reelbase

**Versão:** 0.2 (rascunho para revisão do grupo) · **Data:** 06/12/2026  
**Responsável:** Vítor Camargo da Silva Oliveira (Arquiteto / Tech Lead)  
**Base no código:** commit `542bca6` da `main`

O Reelbase é feito **inteiramente em Django**, num único projeto (monólito modular). O mesmo projeto entrega o front-end (telas em Django Templates com HTML, CSS e JavaScript), o back-end (modelos e regras de negócio), a API REST (Django REST Framework) e o painel administrativo. Ele é a única parte do sistema que fala com o banco de dados e com a API do TMDB. Localmente, cada integrante usa SQLite; em produção, a proposta é publicar na **Railway** com um banco **PostgreSQL** compartilhado.

Neste documento, **implementado** indica algo que já existe no repositório e **planejado** indica algo previsto para a Fase 2.

---

## 1. Componentes e responsabilidades

![Diagrama de componentes](diagrama-componentes.png)

Fonte editável: [`diagrama-componentes.drawio`](diagrama-componentes.drawio) · Vetor: [`diagrama-componentes.svg`](diagrama-componentes.svg)

| Componente | Onde fica | Responsabilidade | Situação |
| --- | --- | --- | --- |
| Navegador do usuário | Desktop ou celular | Exibe as telas e envia formulários por HTTPS | — |
| Telas (Django Templates) | `src/templates/` e views HTML | Páginas de busca, "Meu backlog", listas e relatório, responsivas | Planejado |
| App `contas` | `src/contas/` | Cadastro, login e logout com a sessão do Django (UC01, UC02) | Planejado |
| App `backlog` | `src/backlog/` | Modelos `Filme`, `ItemBacklog` e `Lista`, regras de negócio e relatório (`reports.py`) | Implementado |
| API REST | `src/backlog/views.py`, `urls.py` | Rotas JSON em `/api/`, só para usuário autenticado e só com os dados dele | Implementado |
| Django Admin | `/admin/` | Manutenção do catálogo de filmes e das listas pelo administrador (UC06, UC07) | Implementado |
| Módulo `tmdb` | `src/tmdb/` | Cliente HTTP da API do TMDB, com timeout e tratamento de falhas | Planejado |
| Configuração | `src/reelbase/` | `settings.py` (lê o `.env`), `urls.py` (rotas) e `wsgi.py` (entrada do servidor) | Implementado |
| Banco de dados | SQLite local / PostgreSQL em produção | Guarda usuários, sessões, catálogo, backlog e listas | Local implementado; produção planejada |
| TMDB API v3 | Serviço externo | Fonte dos dados de filmes (título, ano, sinopse, pôster) | Planejado |

**Quem conversa com quem:**

1. O navegador só fala com o Django, por HTTPS.
2. As telas, a API e o admin usam o app `backlog`; nenhum deles acessa o banco por conta própria.
3. Só o app `backlog` e o app `contas` acessam o banco, pelo ORM do Django.
4. Só o módulo `tmdb` acessa o TMDB. O token fica no servidor e nunca chega ao navegador.

---

## 2. Onde fica cada dado

Os dados ficam no banco do próprio Reelbase. O TMDB é consultado na busca, e o filme escolhido é copiado para a tabela `backlog_filme` com o seu `tmdb_id`.

| Dado | Tabela | Conteúdo | Origem |
| --- | --- | --- | --- |
| Usuários | `auth_user` | Nome de usuário, e-mail, senha em hash, se é administrador | Cadastro (UC01) |
| Sessões | `django_session` | Sessão de quem está logado | Login (UC02) |
| Catálogo de filmes | `backlog_filme` | Título, ano de lançamento, `tmdb_id` (único, opcional) | Admin ou importação do TMDB |
| Backlog | `backlog_itembacklog` | Usuário, filme, status, data da mudança de status, nota e comentário; um registro por usuário e filme | Usuário (UC15–UC23) |
| Listas | `backlog_lista` e `backlog_lista_filmes` | Nome da lista, dono e filmes da lista | Usuário (UC11–UC14) |

**Ambientes:**

| Ambiente | Banco | Quem vê os dados |
| --- | --- | --- |
| Desenvolvimento (PC de cada integrante) | SQLite, arquivo `src/db.sqlite3` | Só quem está naquele PC: um filme cadastrado num computador não aparece nos outros |
| Produção (servidor) | PostgreSQL gerenciado pelo provedor | Todos os usuários da aplicação publicada |

O arquivo `db.sqlite3` está no `.gitignore` e não vai para o GitHub.

---

## 3. Fluxos principais

### 3.1 Buscar um filme no TMDB e adicionar ao backlog (planejado)

```mermaid
sequenceDiagram
    actor U as Usuário
    participant V as Django (view de busca)
    participant T as Módulo tmdb
    participant API as TMDB API v3
    participant DB as Banco (Filme, ItemBacklog)

    U->>V: GET /buscar?q=titulo (HTTPS)
    V->>T: buscar("titulo")
    T->>API: GET /search/movie (token Bearer, timeout)
    API-->>T: resultados em JSON
    T-->>V: lista de filmes (título, ano, pôster, tmdb_id)
    V-->>U: página com os resultados
    U->>V: POST adicionar (tmdb_id, status)
    V->>DB: busca Filme pelo tmdb_id; cria se não existir
    V->>DB: cria ItemBacklog (usuário + filme, único)
    V-->>U: redireciona para "Meu backlog"
```

1. O usuário digita o título e envia a busca para o Django.
2. O Django chama o módulo `tmdb`, que faz a requisição ao TMDB com o token do servidor e um tempo limite.
3. O TMDB devolve os resultados em JSON, e o Django monta a página.
4. Ao escolher um filme, o Django procura o `tmdb_id` no banco. Se o filme ainda não existe, ele é criado; se já existe, é reaproveitado. Assim, dois usuários que adicionam o mesmo filme compartilham um único registro em `backlog_filme`.
5. O Django cria o item do backlog. A regra de unicidade usuário + filme impede duplicatas.

**Se o TMDB falhar** (tempo esgotado, sem conexão, limite de requisições HTTP 429 ou resposta inválida), a página mostra uma mensagem e o backlog continua funcionando com os filmes que já estão no banco.

### 3.2 Alterar status, nota ou comentário (implementado na API)

1. O usuário logado envia `PATCH /api/backlog/{id}/`.
2. A view busca o item **só entre os itens desse usuário**; um item de outra conta responde 404.
3. O serializer valida os dados e o modelo grava a data quando o status muda. Limpar o status mantém a nota e o comentário (UC17).

### 3.3 Exportar o relatório (implementado)

1. O usuário logado chama `GET /api/relatorios/exportar/`.
2. A função `get_report_data` (`reports.py`) calcula os totais por status, a média das notas e o número de comentários, só com os dados desse usuário.
3. O Django devolve um arquivo CSV para download. A mesma função deve alimentar a tela e o JSON do relatório, para os três mostrarem os mesmos números.

---

## 4. Implantação

![Diagrama de implantação](diagrama-implantacao.png)

Fonte editável: [`diagrama-implantacao.drawio`](diagrama-implantacao.drawio) · Vetor: [`diagrama-implantacao.svg`](diagrama-implantacao.svg)

| Peça | Função |
| --- | --- |
| Railway (proposta) | Roda o serviço web do Django, com deploy automático a cada push na `main` e HTTPS com domínio `.railway.app` |
| HTTPS da Railway | Certificado TLS automático; todo acesso de fora entra pela porta 443 |
| Gunicorn + Django | Servidor WSGI que roda a aplicação (`reelbase.wsgi`) |
| WhiteNoise | Entrega os arquivos estáticos (CSS, JS, imagens) pelo próprio Django |
| PostgreSQL (Railway) | Serviço de banco no mesmo projeto Railway; a Railway entrega a conexão na variável `DATABASE_URL` |
| Variáveis de ambiente | Configuradas no painel da Railway, nunca no Git |
| GitHub (`main`) | Fonte do deploy: só código revisado em pull request vai para produção |

**Configuração de produção:** `DEBUG=False`, `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` com o domínio publicado, `SECRET_KEY` própria do servidor, `DATABASE_URL` do Postgres da Railway e o `TMDB_READ_ACCESS_TOKEN` só no servidor.

**Por que não Netlify:** a Netlify hospeda sites estáticos e funções serverless, e as Netlify Functions não rodam Python. Uma aplicação Django precisa de um servidor rodando o tempo todo e de um banco, então a Netlify não serve para o Reelbase.

**Plano e custo:** o plano gratuito da Railway dá US$ 1 de uso por mês e coloca os serviços para dormir quando ficam ociosos. O plano Hobby custa US$ 5 por mês, com US$ 5 de uso incluídos, e mantém o serviço sempre ligado. Para a apresentação, o grupo precisa decidir entre o Hobby ou acessar a URL alguns minutos antes, para o serviço acordar.

---

## 5. Decisões de arquitetura

| # | Decisão | Motivo | Alternativa considerada |
| --- | --- | --- | --- |
| DA-1 | Tudo em Django: front-end em Django Templates e back-end no mesmo projeto | Um só projeto, um só deploy e login por sessão, sem CORS nem tokens nas telas. É o que cabe no prazo do grupo | Front-end separado (ex.: React consumindo a API): descartado. Traria um segundo projeto, CORS, tokens e dois deploys |
| DA-2 | PostgreSQL em produção e SQLite no desenvolvimento | Produção precisa de um banco compartilhado e persistente; SQLite não exige instalação no PC de cada integrante | MySQL 8.0, a escolha registrada na Fase 1. A troca muda o README, o DER, o `settings.py` e os requirements (seção 7) |
| DA-3 | O TMDB é chamado só pelo backend | Protege o token e permite tratar falhas e limites num único lugar | Chamar o TMDB pelo navegador (expõe o token) |
| DA-4 | Filme do TMDB copiado para o banco, identificado pelo `tmdb_id` | O backlog e o relatório continuam funcionando sem o TMDB; o `tmdb_id` único evita duplicatas | Consultar o TMDB a cada exibição (mais lento e dependente do serviço) |
| DA-5 | API REST com Django REST Framework | Reaproveita os modelos e as permissões do Django e gera JSON | Views Django que devolvem JSON à mão |
| DA-6 | Hospedagem na Railway | Roda Django, oferece PostgreSQL no mesmo projeto, faz deploy a partir do GitHub e dá HTTPS automático | Netlify (não roda Django) e Render (o PostgreSQL gratuito expira em 30 dias e o serviço gratuito dorme após 15 minutos sem acesso) |

---

## 6. Requisitos não funcionais atendidos pela arquitetura

| Requisito (README) | Como a arquitetura atende |
| --- | --- |
| Desempenho: resposta em até 2 segundos | Tempo limite nas chamadas ao TMDB e dados de filmes salvos no banco local |
| Segurança | Senha em hash pelo Django, token e senhas em variáveis de ambiente, HTTPS em produção, proteção CSRF nas telas, cada consulta filtrada pelo usuário logado |
| Usabilidade | Templates responsivos para desktop e celular |
| Disponibilidade | Falha do TMDB vira mensagem na tela; o resto do sistema segue funcionando |

---

## 7. Pendências

**Decisões que o grupo precisa confirmar:**

- [ ] Confirmar a Railway (DA-6) e o plano: gratuito ou Hobby.
- [ ] Confirmar o PostgreSQL em produção (DA-2).
- [ ] Como terceiros se autenticam na API: token do DRF ou JWT.
- [ ] Se o cadastro manual de filmes pelo admin continua junto com a importação do TMDB.

**Artefatos que mudam se o PostgreSQL for confirmado:**

- [ ] README, seções 4, 5, 8 e 9 (hoje dizem MySQL 8.0).
- [ ] `der.pdf` ("implementação prevista em MySQL 8.0").
- [ ] `src/reelbase/settings.py`: aceitar `DB_ENGINE=postgresql`.
- [ ] Trocar `requirements-mysql.txt` por um arquivo com o driver do PostgreSQL.
- [ ] `settings.py` ler a `DATABASE_URL` da Railway.
- [ ] Acrescentar Gunicorn e WhiteNoise às dependências e à configuração.

---

## 8. Referências

- Django Software Foundation. *Deploying Django*. https://docs.djangoproject.com/en/5.2/howto/deployment/
- Railway. *Pricing Plans*. https://docs.railway.com/pricing/plans
- Railway. *Free Plan*. https://docs.railway.com/pricing/free-plan
- Render. *Deploy for Free*. https://render.com/docs/free
- Netlify Support Forums. *Can I deploy Django on Netlify?* https://answers.netlify.com/t/can-i-deploy-django-on-netlify/8783
- TMDB. *API — Developer documentation*. https://developer.themoviedb.org/
