# Reelbase

![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow) ![Versão](https://img.shields.io/badge/vers%C3%A3o-0.2.0-blue) ![Licença](https://img.shields.io/badge/licen%C3%A7a-acad%C3%AAmica-lightgrey)

**Instituição:** Centro Universitário de Brasília (UniCEUB)  
**Curso:** Superior de Tecnologia em Análise e Desenvolvimento de Sistemas  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** Turma A — 2026.2  
**Professor(a):** Felippe Pires Ferreira  
**Status do projeto:** Em desenvolvimento — Fase 2 (implementação)

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura](#5-arquitetura)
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

---

## 1. Descrição do projeto

*Apresente o contexto, o problema e a solução proposta. Use linguagem objetiva (dois a quatro parágrafos).*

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
| Busca de filmes | Pesquisa local e busca externa pelo TMDB | Implementada |
| Cadastro de filmes | Inclusão no catálogo com dados, gêneros e pôster | Implementada para a administração |
| Visualização de filmes | Exibição de informações como título, sinopse, gênero, lançamento e avaliação | Implementada |
| Backlog de filmes | Adição de filmes à lista pessoal do usuário | Implementada (API) |
| Gerenciamento do backlog | Consulta, alteração e remoção de filmes da lista pessoal | Parcial: consulta e alteração; remoção pendente |
| Listas pessoais | Organização dos filmes em listas do próprio usuário | Implementada (API) |
| Status dos filmes | Classificação dos filmes como Quero assistir, Assistido ou Abandonado | Implementada (API) |
| Avaliação de filmes | Registro de nota e comentário pessoal para filmes assistidos | Implementada (API) |
| Filtros | Busca combinada por gênero, ano e nota média mínima | Implementada no catálogo |
| Relatórios | Exibição de informações consolidadas sobre o backlog do usuário | Implementada |
| Exportação de relatório | Exportação ou impressão das informações do relatório | Implementada (CSV) |
| API REST | Disponibilização dos dados do sistema em formato JSON para consumo externo | Parcial: backlog, listas e relatório |

### Requisitos não funcionais

- **Desempenho:** As operações do sistema e consultas à API devem apresentar resposta em tempo adequado, preferencialmente em até 2 segundos em condições normais de uso.
- **Segurança:** As senhas dos usuários devem ser armazenadas utilizando hash, as credenciais e chaves da API devem ser mantidas em variáveis de ambiente e o sistema deve utilizar HTTPS em produção.
- **Usabilidade:** A interface deve ser intuitiva, responsiva e adaptável para utilização em computadores e dispositivos móveis.
- **Disponibilidade:** O sistema deve permanecer disponível durante o período de utilização e apresentar mensagens adequadas ao usuário caso a API externa do TMDB esteja temporariamente indisponível.

---

## 3. Demonstração

A aplicação já roda localmente com telas para contas, catálogo, busca e relatório.

| Tela | Endereço local | Descrição |
| ---- | -------------- | --------- |
| Início | http://127.0.0.1:8000/ | Links para criar conta e entrar |
| Catálogo | http://127.0.0.1:8000/filmes/ | Busca por título, filtros, detalhes e paginação |
| Novo filme | http://127.0.0.1:8000/filmes/novo/ | Cadastro manual por administrador com permissão |
| Relatório | http://127.0.0.1:8000/relatorio/ | Totais, filmes por status e download do próprio CSV |
| Administração | http://127.0.0.1:8000/admin/ | Cadastro de filmes, listas e itens do backlog |
| API do backlog | http://127.0.0.1:8000/api/backlog/ | Consulta e cadastro de itens do backlog do usuário logado |

**Protótipo:** a definir em [`docs/prototipos/`](docs/prototipos/).  
**Aplicação publicada:** https://projetoreelbase-production.up.railway.app/

---

## 4. Tecnologias utilizadas

| Camada             | Tecnologia                                        | Versão      |
| ------------------ | ------------------------------------------------- | ----------- |
| Linguagem          | Python                                            | 3.12+       |
| Backend            | Django                                            | 5.2 LTS     |
| API REST           | Django REST Framework                             | 3.x         |
| Frontend           | Django Templates, HTML5, CSS3, JavaScript         | —           |
| Banco de dados     | MySQL (produção) / SQLite (desenvolvimento e testes) | versão Railway a confirmar / —  |
| API externa        | TMDB API (The Movie Database)                     | v3          |
| Testes             | Django Test Framework + Postman                   | —           |
| Segurança          | Bandit + OWASP ZAP                                | —           |
| Modelagem          | draw.io                                           | —           |
| Outras ferramentas | Git, GitHub                                       | —           |

---

## 5. Arquitetura

- O Reelbase utilizará uma arquitetura monolítica com Django.
- A interface será feita com Django Templates, HTML, CSS e JavaScript.
- O Django será responsável pelo login, backlog, regras do sistema e comunicação com a TMDB.
- O MySQL será utilizado para armazenar os dados dos usuários e do backlog; a versão exata do serviço Railway ainda precisa ser confirmada com `SELECT VERSION()`.
- A API própria será desenvolvida com Django REST Framework e utilizará JSON.

**Decisões relevantes:**

- Arquitetura monolítica escolhida por ser mais simples de desenvolver e manter.
- MySQL escolhido como banco de dados de produção; SQLite é usado no desenvolvimento local e nos testes, selecionado pela variável `DB_ENGINE`.
- TMDB será utilizada como fonte das informações dos filmes (campo `tmdb_id` no modelo `Filme`).
- Django REST Framework utilizado para a API REST.
- A comunicação com a TMDB será feita pelo backend para não expor a chave da API.

### Endpoints principais

| Método | Rota | Descrição |
| ------ | ---- | --------- |
| GET | `/api/backlog/` | Consultar os filmes do backlog |
| POST | `/api/backlog/` | Adicionar um filme ao backlog |
| GET | `/api/backlog/{id}/` | Consultar um filme específico do backlog |
| PATCH | `/api/backlog/{id}/` | Alterar status, nota ou comentário |
| GET | `/api/relatorios/exportar/` | Baixar relatório CSV do próprio backlog |
| POST | `/api/filmes/{id}/listas/` | Vincular um filme a uma ou mais listas próprias |
| POST | `/api/listas/{id}/filmes/` | Vincular um filme a uma lista própria |
| DELETE | `/api/listas/{id}/filmes/{filme_id}/` | Retirar o filme da lista própria |

Contrato completo da API: [`docs/api/`](docs/api/)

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
├── docs/                     # Documentação do projeto
│   ├── visao/                # Documento de Visão
│   ├── modelagem/
│   │   ├── casos-de-uso/     # Diagrama UML e especificações textuais
│   │   └── banco-de-dados/   # Modelo de dados (fonte editável + exportação)
│   ├── arquitetura/          # Diagramas de componentes/implantação e justificativas
│   ├── api/                  # Contrato da API própria e plano de integração externa
│   ├── prototipos/           # Identidade visual e protótipos das telas
│   ├── planejamento/         # Backlog, responsáveis e cronograma
│   └── seguranca/            # Relatórios SAST e DAST (Fase 2)
├── images/                   # Figuras da documentação geral
├── Dockerfile                # Imagem do serviço web no Railway
├── src/                      # Código-fonte da aplicação
│   ├── backend/              # Projeto e apps Django
│   │   ├── manage.py
│   │   ├── reelbase/         # settings, urls, wsgi e mídia
│   │   ├── contas/           # Cadastro e autenticação
│   │   ├── backlog/          # Catálogo, backlog, listas e relatório
│   │   └── tmdb/             # Cliente da API externa
│   └── frontend/             # Arquivos renderizados pelo Django
│       ├── templates/        # Templates HTML
│       └── static/           # CSS, JavaScript e imagens estáticas
├── tests/                    # Testes automatizados (Fase 2)
└── scripts/                  # Scripts auxiliares de setup e deploy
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
| `Dockerfile`        | Imagem Railway com Gunicorn, WhiteNoise e collectstatic |

O frontend usa Bootstrap 5.3.3 via CDN no [base.html](src/frontend/templates/base.html), apenas para o offcanvas do menu móvel, alertas dispensáveis e collapse dos filtros. O [reelbase.css](src/frontend/static/reelbase.css) é carregado depois do Bootstrap e mantém a identidade visual, os formulários, botões e estados do Reelbase. O asset próprio da home fica em `src/frontend/static/hero-cinema.webp` e é coletado normalmente pelo `collectstatic`.
| `requirements-railway.txt` | Dependências de produção, incluindo MySQL e Gunicorn |
| `tests/`            | Casos de teste e evidências de verificação |
| `scripts/`          | Automação de ambiente e execução |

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

As instruções abaixo executam a base Django desta etapa.

### Pré-requisitos

- Git
- Python 3.12+
- SQLite (padrão para desenvolvimento e testes) ou MySQL (versão Railway a confirmar)
- Token TMDB configurado em `TMDB_READ_ACCESS_TOKEN` para usar Descobrir/importação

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

# 6. (Opcional) Criar um superusuário
python src/backend/manage.py createsuperuser

# 7. Executar a aplicação
python src/backend/manage.py runserver
```

**Acesso local:** http://127.0.0.1:8000

**Aplicação publicada:** https://projetoreelbase-production.up.railway.app/

No Railway, o `Dockerfile` instala `requirements-railway.txt`, executa `collectstatic` e inicia `gunicorn` com `--chdir src/backend`. Para reproduzir manualmente o fluxo de produção:

```bash
python -m pip install -r requirements-railway.txt
python src/backend/manage.py migrate
python src/backend/manage.py collectstatic --noinput
gunicorn --chdir src/backend reelbase.wsgi:application --bind 0.0.0.0:8000
```

Para demonstrar o cadastro de filmes, entre com o superusuário e cadastre as
categorias desejadas do tipo Gênero no painel administrativo. Os pôsteres de
desenvolvimento são gravados em `media/posteres/` por padrão. No Railway, o valor
recomendado é `MEDIA_ROOT=/data/media` com um volume montado em `/data/media`.

Para usar MySQL, instale as dependências com `python -m pip install -r requirements-mysql.txt`
e preencha `DB_ENGINE=mysql` e as opções de conexão no `.env`. O driver
`mysqlclient` pode exigir as bibliotecas de desenvolvimento do MySQL no sistema.

### API de backlog

As rotas usam autenticação de sessão do Django. Faça login no admin ou em outra interface que crie a sessão antes de chamar a API. Cada usuário só enxerga os próprios itens.
Nos exemplos de terminal, `cookies.txt` contém os cookies da sessão autenticada e `CSRF_TOKEN` recebe o valor do cookie `csrftoken` após o login.

```bash
# criar um item (o filme precisa existir)
curl -b cookies.txt -c cookies.txt -X POST http://127.0.0.1:8000/api/backlog/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: $CSRF_TOKEN" \
  -d '{"filme": 1, "status": "Quero assistir"}'

# consultar o próprio backlog
curl -b cookies.txt http://127.0.0.1:8000/api/backlog/

# alterar o status; valores aceitos: Quero assistir, Assistido, Abandonado
curl -b cookies.txt -X PATCH http://127.0.0.1:8000/api/backlog/1/ \
  -H "X-CSRFToken: $CSRF_TOKEN" \
  -H "Content-Type: application/json" -d '{"status": "Assistido"}'

# limpar o status sem apagar nota ou comentário
curl -b cookies.txt -X PATCH http://127.0.0.1:8000/api/backlog/1/ \
  -H "X-CSRFToken: $CSRF_TOKEN" \
  -H "Content-Type: application/json" -d '{"status": null}'
```

O payload também pode atualizar `nota` e `comentario`; a data `status_atualizado_em` é registrada sempre que o status muda.

Para baixar o relatório CSV do usuário autenticado:

```bash
curl -b cookies.txt http://127.0.0.1:8000/api/relatorios/exportar/ \
  -o relatorio-backlog.csv
```

O arquivo contém linhas de resumo por status, total geral, nota média, quantidade de comentários e as informações de cada filme do backlog. Uma conta sem itens recebe o mesmo cabeçalho e totais zerados.

Para organizar um filme em várias listas, envie todos os IDs em uma única operação. Se algum ID for inválido ou pertencer a outra conta, nenhum vínculo é alterado:

```bash
curl -b cookies.txt -X POST http://127.0.0.1:8000/api/filmes/1/listas/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: $CSRF_TOKEN" \
  -d '{"lista_ids": [2, 3]}'

curl -b cookies.txt -X DELETE \
  -H "X-CSRFToken: $CSRF_TOKEN" \
  http://127.0.0.1:8000/api/listas/2/filmes/1/
```

### Implantação

- **Ambiente:** a definir
- **URL de produção:** https://projetoreelbase-production.up.railway.app/
- **Documentação da API:** a definir (OpenAPI/Swagger)
- **Observações:** as variáveis de ambiente devem ser configuradas no painel do provedor; em produção, `DEBUG=False` e HTTPS obrigatório.

---

## 9. Configuração

Variáveis de ambiente usadas pelo sistema. **Nunca publique senhas, tokens ou chaves neste arquivo.**

| Variável                 | Obrigatória | Descrição                                        | Exemplo |
| ------------------------ | ----------- | ------------------------------------------------ | ------- |
| `SECRET_KEY`             | Sim         | Chave secreta do Django                          | `[gerar localmente]` |
| `DEBUG`                  | Sim         | Modo de depuração (`False` em produção)          | `True` |
| `ALLOWED_HOSTS`          | Sim         | Domínios autorizados, separados por vírgula      | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS`   | Produção    | Origens confiáveis para requisições com CSRF     | `https://[dominio]` |
| `DB_ENGINE`              | Não         | `sqlite` (padrão) ou `mysql`                     | `sqlite` |
| `DB_NAME`                | Não         | Arquivo SQLite ou nome do banco MySQL            | `src/db.sqlite3` |
| `DB_USER`                | MySQL       | Usuário do banco                                 | `root` |
| `DB_PASSWORD`            | MySQL       | Senha do banco                                   | `[local]` |
| `DB_HOST`                | MySQL       | Host do banco                                    | `127.0.0.1` |
| `DB_PORT`                | MySQL       | Porta do banco                                   | `3306` |
| `MEDIA_ROOT`             | Não         | Diretório persistente dos pôsteres                | `media` local / `/data/media` Railway |
| `TMDB_READ_ACCESS_TOKEN` | TMDB        | Token Bearer lido somente pelo backend           | `[obter em themoviedb.org]` |
| `TMDB_TIMEOUT`           | Não         | Timeout da chamada externa em segundos            | `5` |

Credenciais reais ficam apenas no arquivo `.env`, que está listado no `.gitignore` e não é versionado.

---

## 10. Testes

```bash
python src/backend/manage.py test contas backlog
```

| Tipo       | Ferramenta                       | O que verifica |
| ---------- | -------------------------------- | -------------- |
| API        | Django/Django REST Framework — `src/backend/contas/tests.py`, `src/backend/backlog/tests*.py` | 87 testes: contas, catálogo, páginas, backlog, listas, notas/comentários, TMDB e CSV |
| Manuais    | Postman ou Insomnia; roteiro em `tests/` | A definir |
| SAST       | Bandit                           | Código-fonte e dependências — relatório em `docs/seguranca/` |
| DAST       | OWASP ZAP                        | Aplicação publicada do próprio grupo — relatório em `docs/seguranca/` |

**Última execução local:** 87 testes passando; a porcentagem de cobertura ainda não foi medida.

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
- **Finalidade:** apoio na organização do repositório e no uso do Git/GitHub; esclarecimento de conceitos técnicos; consulta sobre Python, Django, API REST, JSON, TMDB, MySQL, testes e segurança; apoio na revisão, organização e redação inicial de partes do README; apoio na elaboração do DER e do modelo lógico de dados a partir dos casos de uso definidos pelo grupo, com revisão do grupo.
- **O que NÃO foi delegado à IA:** definição do problema, objetivos, público-alvo, funcionalidades, requisitos, casos de uso e arquitetura.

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
| `0.2.0` | 2026-12-04 | Início da Fase 2: base Django, API de backlog e listas, exportação CSV e correções da documentação da Fase 1 |
| `0.1.0` | 2026-10-05 | Entrega da Fase 1 — documentação e arquitetura |
| `0.0.1` | 2026-10-04 | Estrutura inicial do repositório |

---

## 14. Limitações e próximos passos

### Checklist das sete pendências — atualização de 2026-12-06

1. **Parcial — persistência dos pôsteres no Railway.** O código lê `MEDIA_ROOT`, grava uploads em `media/posteres/` e serve o arquivo em produção por `src/backend/reelbase/media.py`. Falta confirmar o painel: adicionar um volume ao serviço web montado em `/data/media` e definir `MEDIA_ROOT=/data/media`. Depois, preservar o pôster atual copiando-o para o volume, fazer deploy, conferir a URL `https://projetoreelbase-production.up.railway.app/media/posteres/<arquivo>` com HTTP 200, fazer um segundo deploy e repetir a conferência. A evidência de persistência após deploy depende do grupo.
2. **Pendente — plano do Railway.** Não há acesso ao painel nesta sessão; o grupo precisa decidir entre o plano gratuito e o Hobby antes da apresentação.
3. **[x] Verificado — cadastro manual e importação TMDB coexistem.** O cadastro manual continua em `/filmes/novo/`, a descoberta em `/filmes/descobrir/` e a importação em `/filmes/importar/`. Os testes de catálogo preservam o fluxo manual e `tests_tmdb.py` cobre busca/importação. A decisão registrada é manter os dois fluxos; Central do Brasil segue como caso manual validado pela equipe.
4. **[x] Verificado — URL pública.** A aplicação responde em [https://projetoreelbase-production.up.railway.app/](https://projetoreelbase-production.up.railway.app/), e o endereço está documentado na seção de demonstração.
5. **Parcial — README e deploy.** As seções 4, 6 e 8 refletem `src/backend/`, `src/frontend/`, `Dockerfile`, `requirements-railway.txt` e `src/backend/manage.py`. A versão exata do MySQL ainda não foi confirmada por `SELECT VERSION()` no serviço; o grupo deve executar esse comando no MySQL do Railway antes de substituir a descrição genérica.
6. **[x] Verificado — DER e modelo lógico.** A fonte editável [Reelbase_DER_Modelo_Logico.md](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico.md), o [der.drawio](docs/modelagem/banco-de-dados/der.drawio), a exportação [der-atualizado.svg](docs/modelagem/banco-de-dados/der-atualizado.svg) e o [PDF atualizado](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico_atualizado.pdf) refletem as migrações 0001–0007, incluindo descrição de listas, `poster_tmdb`, regra de nota 1–5, limite de comentário e datas de criação/edição. O PDF-base foi preservado em [Reelbase_DER_Modelo_Logico_original.pdf](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico_original.pdf); a confirmação da versão efetiva do MySQL no Railway continua pendente.
7. **[x] Verificado — módulo TMDB.** O cliente em `src/backend/tmdb/client.py` usa `TMDB_READ_ACCESS_TOKEN`, mantém o token no backend, aplica timeout, trata falhas de rede, 401/403/404/429 e JSON incompleto, valida poster seguro e usa `tmdb_id` único. Os testes simulam sucesso, duplicidade, token ausente, timeout, erro de rede, limite e resposta inválida. A validação com o token real no Railway permanece pendente.

### Próximos passos dependentes do grupo/painel

- Montar o volume Railway em `/data/media`, definir `MEDIA_ROOT=/data/media` e comprovar a persistência após redeploy.
- Escolher o plano Railway da apresentação.
- Executar `SELECT VERSION()` no MySQL Railway e registrar a versão exata no README e no DER.
- Exportar o DER para PDF, se esse formato for exigido, e revisar a legibilidade.
- Testar a busca/importação TMDB no ambiente publicado com um token real, sem expor o token em logs ou frontend.

---

## 15. Licença, referências e contato

**Licença:** uso exclusivamente acadêmico — consulte o arquivo [`LICENSE`](LICENSE).

Este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB.

### Documentação complementar

- Documento de Visão: [`docs/visao/`](docs/visao/)
- Casos de uso: [especificações (PDF)](docs/modelagem/casos-de-uso/especificacoes-casos-de-uso-projeto-desenvolvimento-web.pdf) · [diagrama (PDF)](docs/modelagem/casos-de-uso/diagrama-casos-de-uso.pdf) · [diagrama (fonte draw.io)](docs/modelagem/casos-de-uso/diagrama-casos-de-uso.drawio)
- Modelo de dados: [DER editável (draw.io)](docs/modelagem/banco-de-dados/der.drawio) · [fonte editável do documento](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico.md) · [DER exportado (SVG)](docs/modelagem/banco-de-dados/der-atualizado.svg) · [PDF atualizado](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico_atualizado.pdf) · [PDF original preservado](docs/modelagem/banco-de-dados/Reelbase_DER_Modelo_Logico_original.pdf)
- Arquitetura: [`docs/arquitetura/`](docs/arquitetura/)
- Contrato da API e plano de integração externa: [`docs/api/`](docs/api/)
- Identidade visual e protótipos: [`docs/prototipos/`](docs/prototipos/)
- Planejamento: [`docs/planejamento/`](docs/planejamento/)
- Relatórios de segurança: [`docs/seguranca/`](docs/seguranca/) (Fase 2)

### Referências

- FERREIRA, Felippe Pires. *Trabalho Prático — Desenvolvimento de Aplicação Web com Python e Django*. UniCEUB, 2026.
- Django Software Foundation. *Django documentation*. https://docs.djangoproject.com/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- TMDB. *TMDB API — Developer documentation*. https://developer.themoviedb.org/
- OWASP. *ZAP*. https://www.zaproxy.org/

### Contato

Dúvidas sobre o projeto: abra uma [issue no repositório](https://github.com/VitorCso/Projeto_Reelbase/issues).

**Agradecimentos:** Prof. Felippe Pires Ferreira.
