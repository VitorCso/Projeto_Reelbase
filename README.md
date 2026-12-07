<p align="center"><img src="images/reelbase-assinatura.svg" alt="Reelbase" width="320"></p>

# Reelbase

![Status](https://img.shields.io/badge/status-Fase%202-brightgreen) ![Versão](https://img.shields.io/badge/vers%C3%A3o-1.0.0-blue) ![Licença](https://img.shields.io/badge/licen%C3%A7a-acad%C3%AAmica-lightgrey)

**Instituição:** Centro Universitário de Brasília (UniCEUB)  
**Curso:** Superior de Tecnologia em Análise e Desenvolvimento de Sistemas  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** Turma A — 2026.2  
**Professor(a):** Felippe Pires Ferreira  
**Status do projeto:** Fase 2 (implementação) — aplicação publicada  
**Aplicação:** https://projetoreelbase-production.up.railway.app/  
**Documentação da API:** https://projetoreelbase-production.up.railway.app/api/docs/

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura e API](#5-arquitetura-e-api)
- [6. Organização dos diretórios](#6-organização-dos-diretórios)
- [7. Participantes](#7-participantes)
- [8. Como executar](#8-como-executar)
- [9. Configuração](#9-configuração)
- [10. Testes](#10-testes)
- [11. Uso de inteligência artificial](#11-uso-de-inteligência-artificial)
- [12. Contribuição e fluxo de trabalho](#12-contribuição-e-fluxo-de-trabalho)
- [13. Histórico de versões](#13-histórico-de-versões)
- [14. Limitações e próximos passos](#14-limitações-e-próximos-passos)
- [15. Licença, referências e contato](#15-licença-referências-e-contato)
- [16. Quadro de submissão](#16-quadro-de-submissão)

---

## 1. Descrição do projeto

O Reelbase é uma aplicação web voltada para usuários que desejam organizar e acompanhar os filmes que pretendem assistir, já assistiram ou decidiram abandonar. A proposta surge da dificuldade de manter essas informações centralizadas de forma simples e acessível.

A aplicação funcionará como um backlog pessoal de filmes, permitindo que o usuário pesquise títulos, adicione filmes à sua lista, altere o status de acompanhamento e registre informações próprias, como notas e comentários.

Os dados dos filmes exibidos na aplicação são obtidos da API do [TMDB](https://www.themoviedb.org/). As informações pessoais do usuário, como status, avaliação e comentário, serão gerenciadas pelo próprio Reelbase.

### Objetivos

- **Objetivo geral:** centralizar e facilitar a organização do acompanhamento pessoal de filmes.
- **Objetivos específicos:**

  - Permitir a busca de filmes pela API do TMDB.
  - Permitir adicionar filmes ao backlog.
  - Permitir organizar filmes por status.
  - Permitir adicionar notas e comentários.
  - Permitir filtrar e consultar os filmes salvos.
  - Exibir um resumo das informações do backlog.

### Público-alvo

- Pessoas que consomem filmes com frequência e desejam manter um controle pessoal dos títulos que pretendem assistir, já assistiram ou abandonaram.

---

## 2. Funcionalidades


| Funcionalidade | Descrição | Status |
| -------------- | --------- | ------ |
| Autenticação | Cadastro, login por usuário ou e-mail e logout por sessão | Implementada |
| Busca de filmes | Pesquisa no catálogo local e busca externa no TMDB (Descobrir) | Implementada |
| Cadastro de filmes | Inclusão manual com dados, gêneros e pôster, ou importação pelo TMDB | Implementada (administração) |
| Remoção de filmes | Exclusão do catálogo com confirmação | Implementada (administração) |
| Categorias | Criação, alteração e remoção de gêneros usados nos filtros | Implementada (administração) |
| Visualização de filmes | Título, sinopse, gêneros, ano, duração, pôster, nota média e comentários | Implementada |
| Backlog de filmes | Adição, consulta, alteração e remoção de filmes na lista pessoal | Implementada (páginas e API) |
| Status dos filmes | Quero assistir, Assistido ou Abandonado, com data da última mudança | Implementada (páginas e API) |
| Avaliação de filmes | Nota de 1 a 5 e comentário de até 1000 caracteres, com edição e remoção | Implementada (páginas e API) |
| Listas pessoais | Criação e exclusão de listas; inclusão e retirada de filmes | Implementada (páginas e API) |
| Filtros | Busca combinada por título, gênero, ano e nota média mínima | Implementada (páginas e API) |
| Relatórios | Totais por status, nota média, comentários e filmes do backlog | Implementada (página e API JSON) |
| Exportação de relatório | Download em CSV compatível com Excel | Implementada |
| API REST | API v1 documentada em OpenAPI/Swagger, com catálogo público e token | Implementada |

### Requisitos não funcionais

- **Desempenho:** As operações do sistema e consultas à API devem apresentar resposta em tempo adequado, preferencialmente em até 2 segundos em condições normais de uso.
- **Segurança:** As senhas dos usuários devem ser armazenadas utilizando hash, as credenciais e chaves da API devem ser mantidas em variáveis de ambiente e o sistema deve utilizar HTTPS em produção.
- **Usabilidade:** A interface deve ser intuitiva, responsiva e adaptável para utilização em computadores e dispositivos móveis.
- **Disponibilidade:** O sistema deve permanecer disponível durante o período de utilização e apresentar mensagens adequadas ao usuário caso a API externa do TMDB esteja temporariamente indisponível.

---

## 3. Demonstração

| Tela | Produção | Descrição |
| ---- | -------- | --------- |
| Início | [/](https://projetoreelbase-production.up.railway.app/) | Apresentação, cadastro e entrada |
| Catálogo | [/filmes/](https://projetoreelbase-production.up.railway.app/filmes/) | Busca por título, filtros, detalhes e paginação |
| Descobrir | [/filmes/descobrir/](https://projetoreelbase-production.up.railway.app/filmes/descobrir/) | Busca no TMDB e importação para o catálogo |
| Meu backlog | [/backlog/](https://projetoreelbase-production.up.railway.app/backlog/) | Filmes do usuário por status |
| Minhas listas | [/listas/](https://projetoreelbase-production.up.railway.app/listas/) | Listas pessoais |
| Relatório | [/relatorio/](https://projetoreelbase-production.up.railway.app/relatorio/) | Indicadores do backlog e download do CSV |
| Cadastrar filme | [/filmes/novo/](https://projetoreelbase-production.up.railway.app/filmes/novo/) | Cadastro manual (administração) |
| Categorias | [/categorias/](https://projetoreelbase-production.up.railway.app/categorias/) | Gêneros do catálogo (administração) |
| Documentação da API | [/api/docs/](https://projetoreelbase-production.up.railway.app/api/docs/) | Swagger UI da API v1 |
| Administração | [/admin/](https://projetoreelbase-production.up.railway.app/admin/) | Painel do Django |

Localmente, troque o domínio por `http://127.0.0.1:8000`.

### Contas de demonstração

O comando `popular_demo` cria 20 filmes, 10 gêneros e as contas abaixo. Em produção ele roda a cada deploy quando a variável `DEMO_PASSWORD` está definida. A senha é a mesma para as três contas e é informada ao professor no quadro de submissão; ela não fica no repositório.

| Usuário | Perfil | O que mostra |
| ------- | ------ | ------------ |
| `demo_ana` | Usuária comum | Backlog com os três status, notas, comentários e a lista "Favoritos" |
| `demo_bruno` | Usuário comum | Outro backlog, para comparar médias e isolamento de dados |
| `demo_admin` | Staff sem superusuário | Cadastro e remoção de filmes, categorias e relatório de outros usuários |

**Identidade visual:** [`docs/prototipos/`](docs/prototipos/).

---

## 4. Tecnologias utilizadas

| Camada             | Tecnologia                                        | Versão      |
| ------------------ | ------------------------------------------------- | ----------- |
| Linguagem          | Python                                            | 3.12        |
| Backend            | Django                                            | 5.2 LTS     |
| API REST           | Django REST Framework + drf-spectacular (OpenAPI) | 3.x / 0.28+ |
| Frontend           | Django Templates, HTML5, CSS3, Bootstrap (CDN)    | Bootstrap 5.3.3 |
| Tipografia         | Archivo e IBM Plex Sans (Google Fonts)            | —           |
| Banco de dados     | MySQL (produção) / SQLite (desenvolvimento e testes) | 8.4 LTS [confirmar] / — |
| Hospedagem         | Railway (Dockerfile, Gunicorn, WhiteNoise)        | —           |
| API externa        | TMDB API (The Movie Database)                     | v3          |
| Testes             | Django Test Framework, coverage.py, Postman/Newman | —          |
| Modelagem          | draw.io                                           | —           |
| Outras ferramentas | Git, GitHub                                       | —           |

---

## 5. Arquitetura e API

- Um único projeto Django, com o backend em `src/backend/` (apps `contas`, `backlog` e `tmdb`) e a interface em `src/frontend/` (templates e arquivos estáticos).
- O Django cuida do login por sessão, do catálogo, do backlog, das regras de negócio, da API REST e da comunicação com o TMDB.
- O MySQL guarda usuários, catálogo, backlog e listas; o SQLite é usado no desenvolvimento local e nos testes, escolhido pela variável `DB_ENGINE`.
- A API própria usa Django REST Framework, responde em JSON e é documentada em OpenAPI pelo drf-spectacular.
- A chamada ao TMDB acontece só no backend, para o token nunca chegar ao navegador.

Detalhes, diagramas e decisões: [`docs/arquitetura/`](docs/arquitetura/).

### API REST v1

URL-base: `https://projetoreelbase-production.up.railway.app/api/v1/`

- **Documentação interativa:** [`/api/docs/`](https://projetoreelbase-production.up.railway.app/api/docs/) (Swagger UI) · esquema OpenAPI em [`/api/schema/`](https://projetoreelbase-production.up.railway.app/api/schema/) e em [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
- **Autenticação:** `POST /api/v1/token/` com usuário (ou e-mail) e senha devolve um token; envie `Authorization: Token <token>`. A sessão do navegador também é aceita.
- **Limites:** 60 requisições por minuto sem login e 600 por minuto por usuário; acima disso, 429.
- **Paginação:** `page` e `page_size` (até 100) nas listagens de filmes e de backlog.

| Método | Rota | Acesso | Descrição |
| ------ | ---- | ------ | --------- |
| POST | `/api/v1/token/` | Público | Obter token |
| GET | `/api/v1/generos/` | Público | Gêneros do catálogo |
| GET | `/api/v1/filmes/` | Público | Buscar filmes (`q`, `genero`, `ano`, `avaliacao`) |
| GET | `/api/v1/filmes/{id}/` | Público | Detalhar filme |
| GET, POST | `/api/v1/backlog/` | Token | Listar (filtro `status`) e adicionar itens do próprio backlog |
| GET, PUT, PATCH, DELETE | `/api/v1/backlog/{id}/` | Token | Consultar, alterar e remover um item |
| GET | `/api/v1/listas/` | Token | Listas do usuário |
| POST | `/api/v1/listas/{id}/filmes/` | Token | Adicionar filme a uma lista |
| DELETE | `/api/v1/listas/{id}/filmes/{filme_id}/` | Token | Retirar filme da lista |
| POST | `/api/v1/filmes/{id}/listas/` | Token | Adicionar filme a várias listas de uma vez |
| GET | `/api/v1/relatorio/` | Token | Relatório do backlog em JSON |
| GET | `/api/v1/relatorio/csv/` | Token | Relatório do backlog em CSV |

As rotas anteriores sem versão (`/api/backlog/`, `/api/relatorios/exportar/` etc.) continuam respondendo, mas a referência é a v1.

---

## 6. Organização dos diretórios

```
.
├── README.md                 # Documentação principal do projeto
├── LICENSE                   # Termos de uso acadêmico
├── .gitignore                # Arquivos que não devem ser versionados
├── .env.example              # Modelo de variáveis de ambiente
├── requirements.txt          # Dependências (SQLite)
├── requirements-mysql.txt    # Dependências + driver do MySQL
├── requirements-railway.txt  # Dependências do serviço Railway
├── Dockerfile                # Imagem da Railway: migrate, popular_demo e Gunicorn
├── docs/                     # Documentação do projeto
│   ├── visao/                # Documento de Visão
│   ├── modelagem/
│   │   ├── casos-de-uso/     # Diagrama UML e especificações textuais
│   │   └── banco-de-dados/   # Modelo de dados (fonte editável + exportação)
│   ├── arquitetura/          # Diagramas de componentes/implantação e justificativas
│   ├── api/                  # OpenAPI da API v1, contrato e plano de integração externa
│   ├── prototipos/           # Identidade visual e protótipos das telas
│   ├── planejamento/         # Backlog, responsáveis e cronograma
│   └── seguranca/            # Relatórios de segurança
├── images/                   # Figuras do README (assinatura visual, semáforo de IA)
├── src/                      # Código-fonte da aplicação
│   ├── backend/              # Projeto e apps Django
│   │   ├── manage.py
│   │   ├── reelbase/         # settings, urls, wsgi e mídia
│   │   ├── contas/           # Cadastro e autenticação
│   │   ├── backlog/          # Catálogo, backlog, listas, relatório, API v1 e popular_demo
│   │   └── tmdb/             # Cliente da API externa
│   └── frontend/             # Arquivos renderizados pelo Django
│       ├── templates/        # Templates HTML, incluindo 404 e 500
│       └── static/           # CSS e imagens
├── tests/                    # Coleção Postman, roteiro manual e evidências
└── scripts/                  # Scripts auxiliares
```

| Diretório / arquivo | Função |
| ------------------- | ------ |
| `README.md`         | Apresentação do projeto e guia de navegação pelos documentos |
| `LICENSE`           | Condições de uso do código e da documentação |
| `.env.example`      | Lista das variáveis necessárias, sem credenciais reais |
| `docs/`             | Artefatos de análise, modelagem, planejamento e segurança |
| `images/`           | Figuras do README (não usar para diagramas de modelagem) |
| `src/backend/`      | Projeto Django, apps, migrações e `manage.py` |
| `src/frontend/`     | Templates e arquivos estáticos usados pelo Django |
| `Dockerfile`        | Imagem da Railway: `collectstatic` no build; `migrate`, `popular_demo` (opcional) e Gunicorn na inicialização |
| `requirements-railway.txt` | Dependências de produção, incluindo MySQL e Gunicorn |
| `tests/`            | Coleção Postman, roteiro de teste manual e evidências de execução |
| `scripts/`          | Automação auxiliar (geração do PDF do DER) |

O frontend carrega o Bootstrap 5.3.3 por CDN no [base.html](src/frontend/templates/base.html), usado no menu móvel (offcanvas), nos alertas e no recolhimento dos filtros. O [reelbase.css](src/frontend/static/reelbase.css) vem depois do Bootstrap e define a identidade visual. As fontes Archivo e IBM Plex Sans vêm do Google Fonts.

Todo diagrama é versionado com o **arquivo-fonte editável** e uma **exportação em PDF, PNG ou SVG**.

---

## 7. Participantes

| Nome                           | Matrícula | Função no projeto |
| ------------------------------ | --------- | ----------------- |
| Vítor Camargo da Silva Oliveira | 22504727  | Arquiteto / Tech Lead       |
| Luís Eduardo Carvalho Ferreira | 22505715  | Backend / Banco de Dados            |
| Raphael Salvini Bourrus Henriques | 22501827  | Frontend / UI       |

**Professor responsável:** Felippe Pires Ferreira

---

## 8. Como executar

### Pré-requisitos

- Git
- Python 3.12+
- SQLite (padrão para desenvolvimento e testes) ou MySQL 8.4
- Token TMDB em `TMDB_READ_ACCESS_TOKEN` para usar Descobrir e a importação

### Instalação e execução

```bash
# 1. Clonar o repositório
git clone https://github.com/VitorCso/Projeto_Reelbase.git
cd Projeto_Reelbase

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 3. Instalar as dependências para SQLite
python -m pip install -r requirements.txt

# 4. Configurar as variáveis de ambiente
cp .env.example .env        # Windows: copy .env.example .env
# edite o arquivo .env com as credenciais locais

# 5. Aplicar as migrations a partir da raiz do repositório
python src/backend/manage.py migrate

# 6. (Opcional) Criar dados e contas de demonstração (defina DEMO_PASSWORD no .env)
python src/backend/manage.py popular_demo

# 7. (Opcional) Criar um superusuário
python src/backend/manage.py createsuperuser

# 8. Executar a aplicação
python src/backend/manage.py runserver
```

**Acesso local:** http://127.0.0.1:8000 · **Swagger local:** http://127.0.0.1:8000/api/docs/

Para usar MySQL, instale `requirements-mysql.txt` e preencha `DB_ENGINE=mysql` e as opções de conexão no `.env`. O driver `mysqlclient` pode exigir as bibliotecas de desenvolvimento do MySQL no sistema.

### Usando a API

```bash
BASE=https://projetoreelbase-production.up.railway.app

# catálogo público, sem login
curl "$BASE/api/v1/filmes/?q=central&page_size=5"

# obter um token (usuário ou e-mail)
curl -X POST "$BASE/api/v1/token/" -H "Content-Type: application/json" \
  -d '{"username": "demo_ana", "password": "<senha>"}'

# usar o token
TOKEN=<token recebido>
curl -H "Authorization: Token $TOKEN" "$BASE/api/v1/backlog/?status=Assistido"
curl -X POST -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"filme": 1, "status": "Quero assistir"}' "$BASE/api/v1/backlog/"
curl -X PATCH -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"status": "Assistido", "nota": 5}' "$BASE/api/v1/backlog/<id>/"
curl -H "Authorization: Token $TOKEN" "$BASE/api/v1/relatorio/"
```

Todos os endpoints, parâmetros, exemplos e códigos de erro estão no [Swagger](https://projetoreelbase-production.up.railway.app/api/docs/).

### Implantação

- **Ambiente:** Railway, com o serviço web construído pelo `Dockerfile` e um serviço MySQL.
- **Build:** instala `requirements-railway.txt` e executa `collectstatic`.
- **Inicialização:** executa `migrate`; executa `popular_demo` se `DEMO_PASSWORD` estiver definida (uma falha nele não impede o site de subir); inicia o Gunicorn.
- **Produção:** `DEBUG` desligado automaticamente na Railway, HTTPS obrigatório com HSTS, cookies seguros e o domínio público adicionado a `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`.
- **Pôsteres enviados:** gravados em `MEDIA_ROOT`; na Railway, use um volume montado em `/data/media` com `MEDIA_ROOT=/data/media`.
- **URL de produção:** https://projetoreelbase-production.up.railway.app/

---

## 9. Configuração

Variáveis de ambiente usadas pelo sistema. **Nunca publique senhas, tokens ou chaves neste arquivo.**

| Variável                 | Obrigatória | Descrição                                        | Exemplo |
| ------------------------ | ----------- | ------------------------------------------------ | ------- |
| `SECRET_KEY`             | Produção    | Chave secreta do Django                          | `[gerar localmente]` |
| `DEBUG`                  | Não         | Modo de depuração (desligado por padrão na Railway) | `True` local |
| `ALLOWED_HOSTS`          | Não         | Domínios autorizados, separados por vírgula (o domínio da Railway entra sozinho) | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS`   | Não         | Origens extras confiáveis para CSRF (o domínio da Railway entra sozinho) | `https://[dominio]` |
| `DB_ENGINE`              | Não         | `sqlite` (padrão) ou `mysql`                     | `sqlite` |
| `DB_NAME`                | Não         | Arquivo SQLite ou nome do banco MySQL            | `src/db.sqlite3` |
| `DB_USER`                | MySQL       | Usuário do banco                                 | `root` |
| `DB_PASSWORD`            | MySQL       | Senha do banco                                   | `[local]` |
| `DB_HOST`                | MySQL       | Host do banco                                    | `127.0.0.1` |
| `DB_PORT`                | MySQL       | Porta do banco                                   | `3306` |
| `MEDIA_ROOT`             | Não         | Diretório persistente dos pôsteres               | `media` local / `/data/media` Railway |
| `TMDB_READ_ACCESS_TOKEN` | TMDB        | Token Bearer lido somente pelo backend           | `[obter em themoviedb.org]` |
| `TMDB_TIMEOUT`           | Não         | Timeout da chamada externa em segundos           | `5` |
| `API_LIMITE_ANONIMO`     | Não         | Limite de requisições sem login                  | `60/min` |
| `API_LIMITE_USUARIO`     | Não         | Limite de requisições por usuário autenticado    | `600/min` |
| `DEMO_PASSWORD`          | Não         | Senha das contas de demonstração do `popular_demo` | `[definir no painel]` |

Credenciais reais ficam apenas no arquivo `.env`, que está listado no `.gitignore` e não é versionado, e nas variáveis do serviço na Railway.

---

## 10. Testes

```bash
python src/backend/manage.py test --noinput
```

| Tipo | Ferramenta | Onde | Resultado |
| ---- | ---------- | ---- | --------- |
| Automatizados (páginas, regras, API, TMDB simulado, demonstração e páginas de erro) | Django Test Framework | `src/backend/*/tests*.py` | 113 testes passando — [saída](tests/evidencias/testes-automatizados.txt) |
| Cobertura | coverage.py | [`tests/evidencias/cobertura.txt`](tests/evidencias/cobertura.txt) | 94% das linhas |
| API | Postman / Newman | [`tests/postman/`](tests/postman/) | 32 requisições, 58 verificações — [execução local](tests/evidencias/postman-local.txt) |
| Manual | Roteiro por caso de uso | [`tests/roteiro-manual.md`](tests/roteiro-manual.md) | Executado no site publicado [preencher data] |

Mais detalhes em [`tests/README.md`](tests/README.md).

---

## 11. Uso de inteligência artificial

Este repositório segue a política de uso de IA da disciplina (semáforo pedagógico):

![Política de uso de IA — semáforo](images/semaforo.png)

| Situação                    | Significado |
| --------------------------- | ----------- |
| **Vermelho — uso proibido** | Atividades de autonomia intelectual (ex.: provas presenciais sem consulta). |
| **Amarelo — uso limitado**  | IA pode ser ferramenta auxiliar, desde que haja declaração de uso. |
| **Verde — uso permitido**   | Uso livre ao longo da atividade acadêmica. |

### Declaração de uso

- **Houve uso de IA neste projeto?** Sim
- **Ferramentas utilizadas:** ChatGPT (OpenAI) e Claude (Anthropic)
- **Finalidade:** apoio na organização do repositório e no uso do Git/GitHub; esclarecimento de conceitos técnicos; consulta sobre Python, Django, API REST, JSON, TMDB, MySQL, testes e segurança; apoio na revisão, organização e redação inicial de partes do README; apoio na elaboração do DER e do modelo lógico de dados a partir dos casos de uso definidos pelo grupo, com revisão do grupo; na Fase 2, apoio na implementação e revisão de código (API v1 e documentação OpenAPI, integração com o TMDB, deploy, dados de demonstração e interface), na escrita de testes automatizados e da coleção Postman e na atualização deste README, sempre revisados, testados e integrados pelo grupo por meio de pull requests.
- **O que NÃO foi delegado à IA:** definição do problema, objetivos, público-alvo, funcionalidades, requisitos e casos de uso. As decisões de arquitetura (Django com front-end e back-end em pastas separadas, MySQL, Railway e TMDB) foram tomadas pelo grupo; a IA apoiou a redação do documento de arquitetura e o desenho dos diagramas a partir dessas decisões.

---

## 12. Contribuição e fluxo de trabalho

### Branches

- `main` — versão estável para avaliação
- `feat/[nome]` — nova funcionalidade
- `fix/[nome]` — correção de defeito
- `docs/[nome]` — alterações só de documentação (ex.: `docs/visao`, `docs/casos-de-uso`)

### Commits

Mensagens curtas, no imperativo, seguindo o padrão:

- `feat: adiciona busca de filmes`
- `fix: corrige validação de formulário`
- `docs: adiciona documento de visão`
- `chore: atualiza dependências`

### Passos

1. Criar uma branch a partir de `main`.
2. Fazer as alterações e commitar **pela própria conta do GitHub**.
3. Abrir um *pull request* para revisão de outro integrante.
4. Integrar à `main` somente após a revisão.

**Issues e quadro de tarefas:** [GitHub Issues](https://github.com/VitorCso/Projeto_Reelbase/issues)

---

## 13. Histórico de versões

| Versão  | Data       | Descrição |
| ------- | ---------- | --------- |
| `1.0.0` | 2026-12-07 | Entrega da Fase 2: API v1 com Swagger e token, catálogo público, integração com o TMDB, dados de demonstração, páginas de erro, coleção Postman, roteiro manual e README atualizado |
| `0.3.0` | 2026-12-06 | Backlog, listas, categorias, nota e comentário pelas páginas; redesenho da interface; deploy na Railway |
| `0.2.0` | 2026-12-04 | Início da Fase 2: base Django, API de backlog e listas, exportação CSV e correções da documentação da Fase 1 |
| `0.1.0` | 2026-10-05 | Entrega da Fase 1 — documentação e arquitetura |
| `0.0.1` | 2026-10-04 | Estrutura inicial do repositório |

---

## 14. Limitações e próximos passos

### Situação da entrega

- [x] Aplicação publicada com HTTPS: https://projetoreelbase-production.up.railway.app/
- [x] API REST v1 documentada em OpenAPI/Swagger, com catálogo público, token e limites de uso.
- [x] Integração com o TMDB com timeout, tratamento de falhas e token só no backend.
- [x] Migrations aplicadas automaticamente a cada deploy.
- [x] Dados e contas de demonstração (`popular_demo`).
- [x] DER e modelo lógico atualizados até a migration 0007.
- [ ] Versão exata do MySQL na Railway confirmada com `SELECT VERSION();` [confirmar] e registrada aqui, na arquitetura e no DER.
- [ ] Volume da Railway montado em `/data/media` com `MEDIA_ROOT=/data/media`, e persistência de um pôster comprovada após redeploy.
- [ ] Token do TMDB validado no site publicado com uma importação real.
- [ ] Roteiro manual executado no site publicado e preenchido.
- [ ] Plano da Railway que mantenha o site no ar até o fim da avaliação.
- **SAST e DAST:** dispensados pelo professor em [data e forma — preencher].

### Limitações conhecidas

- Pôsteres enviados manualmente dependem do volume da Railway; os importados do TMDB usam a URL do próprio TMDB.
- O catálogo das páginas exige login; o catálogo público fica disponível pela API.
- O token da API não expira: para revogá-lo, apague-o no painel de administração.

---

## 15. Licença, referências e contato

**Licença:** uso exclusivamente acadêmico — consulte o arquivo [`LICENSE`](LICENSE).

Este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB.

### Documentação complementar

- Documento de Visão: [`docs/visao/`](docs/visao/)
- Casos de uso: [especificações (PDF)](docs/modelagem/casos-de-uso/especificacoes-casos-de-uso-projeto-desenvolvimento-web.pdf) · [diagrama (PDF)](docs/modelagem/casos-de-uso/diagrama-casos-de-uso.pdf) · [diagrama (fonte draw.io)](docs/modelagem/casos-de-uso/diagrama-casos-de-uso.drawio)
- Modelo de dados: [DER editável (draw.io)](docs/modelagem/banco-de-dados/der.drawio) · [fonte editável do documento](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico.md) · [DER exportado (SVG)](docs/modelagem/banco-de-dados/der-atualizado.svg) · [documento do DER (PDF)](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico.pdf) · [PDF original preservado](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico_original.pdf)
- Arquitetura: [`docs/arquitetura/`](docs/arquitetura/)
- API: [Swagger em produção](https://projetoreelbase-production.up.railway.app/api/docs/) · [OpenAPI (YAML)](docs/api/openapi.yaml) · contrato e plano de integração externa em [`docs/api/`](docs/api/)
- Identidade visual e protótipos: [`docs/prototipos/`](docs/prototipos/)
- Planejamento: [`docs/planejamento/`](docs/planejamento/) · [issues e pull requests](https://github.com/VitorCso/Projeto_Reelbase/issues)
- Testes e evidências: [`tests/`](tests/)
- Segurança: [`docs/seguranca/`](docs/seguranca/)

### Referências

- FERREIRA, Felippe Pires. *Trabalho Prático — Desenvolvimento de Aplicação Web com Python e Django*. UniCEUB, 2026.
- Django Software Foundation. *Django documentation*. https://docs.djangoproject.com/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- TMDB. *TMDB API — Developer documentation*. https://developer.themoviedb.org/
- drf-spectacular. *Documentation*. https://drf-spectacular.readthedocs.io/

### Contato

Dúvidas sobre o projeto: abra uma [issue no repositório](https://github.com/VitorCso/Projeto_Reelbase/issues).

**Agradecimentos:** Prof. Felippe Pires Ferreira.

---

## 16. Quadro de submissão

| Entrega | Informação | Preenchimento do grupo |
| ------- | ---------- | ---------------------- |
| Fase 1 | URL do repositório GitHub | https://github.com/VitorCso/Projeto_Reelbase |
| Fase 1 | Commit ou tag da entrega | [preencher] |
| Fase 2 | URL da aplicação | https://projetoreelbase-production.up.railway.app/ |
| Fase 2 | URL da documentação da API | https://projetoreelbase-production.up.railway.app/api/docs/ |
| Fase 2 | Commit ou tag final | [preencher — sugestão: tag `v1.0.0-fase2`] |
| Fase 2 | Local dos relatórios de segurança | Dispensados pelo professor — ver seção 14 |
