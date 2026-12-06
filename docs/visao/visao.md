# Documento de Visão do Reelbase

**Versão:** 1 · **Data:** 06/12/2026  
**Responsável:** _Raphael_  
**Base no código:** commit `3529e96` da `main`

O Reelbase é uma aplicação web de **backlog pessoal de filmes**: o usuário pesquisa títulos, guarda os que quer assistir, marca os que já viu ou abandonou e registra nota e comentário. Este documento reúne, num só lugar, a visão do produto que o grupo já definiu no README, nas especificações de casos de uso, no DER e na arquitetura. Cada seção indica de onde veio o conteúdo, e o que ainda não foi definido aparece como _a definir pelo grupo_ e está listado nas Pendências.

Neste documento, **implementado** indica algo que já existe no repositório e **planejado** indica algo previsto para a Fase 2.

---

## 1. Problema e oportunidade


Quem assiste a muitos filmes tem dificuldade de manter centralizado, de forma simples e acessível, o que pretende assistir, o que já assistiu e o que decidiu abandonar. O Reelbase resolve isso funcionando como um backlog pessoal de filmes.

| Item | Descrição |
| --- | --- |
| O problema | Dificuldade de manter centralizadas, de forma simples e acessível, as informações sobre os filmes que a pessoa pretende assistir, já assistiu ou abandonou |
| Afeta | Pessoas que consomem filmes com frequência e querem um controle pessoal desses títulos |
| Impacto | _a definir pelo grupo_ |
| Uma boa solução | Um backlog pessoal de filmes em que o usuário pesquisa títulos, adiciona filmes à lista, altera o status de acompanhamento e registra nota e comentário |

---

## 2. Objetivos


**Objetivo geral:** centralizar e facilitar a organização do acompanhamento pessoal de filmes.

**Objetivos específicos:**

1. Permitir a busca de filmes pela API do TMDB.
2. Permitir adicionar filmes ao backlog.
3. Permitir organizar filmes por status.
4. Permitir adicionar notas e comentários.
5. Permitir filtrar e consultar os filmes salvos.
6. Exibir um resumo das informações do backlog.

**Como medir se os objetivos foram atingidos:** _a definir pelo grupo._

---

## 3. Partes interessadas e usuários


### Usuários do sistema

| Ator | Tipo | O que faz no sistema |
| --- | --- | --- |
| Usuário | Primário | Busca filmes, dá nota, escreve comentários e cria listas |
| Administrador | Primário | Cadastra filmes no catálogo e cria categorias e filtros |

O Administrador é um **perfil** do usuário, e não um tipo de conta separado: toda conta nasce com o perfil Usuário, e o perfil Administrador é atribuído pelo painel administrativo (DER, decisão D1 e regra RN-02).

**Público-alvo:** pessoas que consomem filmes com frequência e desejam manter um controle pessoal dos títulos que pretendem assistir, já assistiram ou abandonaram.

### Demais partes interessadas

| Parte interessada | Papel |
| --- | --- |
| Vítor Camargo da Silva Oliveira | Arquiteto / Tech Lead |
| Luís Eduardo Carvalho Ferreira | Backend / Banco de Dados |
| Raphael Salvini Bourrus Henriques | Frontend / UI |
| Felippe Pires Ferreira | Professor responsável pela disciplina e pela avaliação |
| TMDB (The Movie Database) | Fornecedor dos dados dos filmes pela API v3; exige a atribuição "Este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB" |

---

## 4. Visão geral do produto


### Posicionamento

| Item | Descrição |
| --- | --- |
| Para | Pessoas que consomem filmes com frequência |
| Que | Precisam de um controle pessoal do que querem assistir, já assistiram ou abandonaram |
| O Reelbase é | Uma aplicação web de backlog pessoal de filmes |
| Que | Permite pesquisar títulos, organizar os filmes por status e em listas, registrar nota e comentário e ver um resumo do próprio backlog |
| Diferente de | _a definir pelo grupo_ |
| Nosso produto | _a definir pelo grupo_ |

### Como o produto funciona

Os dados dos filmes vêm da API do TMDB, e as informações pessoais do usuário (status, avaliação e comentário) são gerenciadas pelo próprio Reelbase. A aplicação é um monólito em Django, com as páginas em Django Templates, uma API REST própria em JSON (Django REST Framework) para consumo externo e banco MySQL em produção. Os detalhes estão em [`docs/arquitetura/arquitetura.md`](../arquitetura/arquitetura.md).

---

## 5. Funcionalidades


| Funcionalidade | Descrição | Casos de uso | Situação (README) |
| --- | --- | --- | --- |
| Autenticação | Cadastro, login por usuário ou e-mail e logout por sessão | UC01, UC02 | Implementada |
| Busca de filmes | Pesquisa pelo título no catálogo local | UC03 | Implementada |
| Filtros | Busca combinada por gênero, ano e nota média mínima | UC04 | Implementada no catálogo |
| Visualização de filmes | Exibição de título, sinopse, gênero, lançamento e avaliação | UC03 | Implementada |
| Cadastro de filmes | Inclusão e remoção no catálogo, com dados, gêneros e pôster | UC06, UC07 | Implementada para a administração |
| Categorias e filtros | Criação, alteração e remoção das categorias usadas nos filtros | UC08, UC09, UC10 | _a definir pelo grupo_ (não aparece no README) |
| Listas pessoais | Organização dos filmes em listas do próprio usuário | UC11 a UC14 | Implementada (API) |
| Backlog de filmes | Adição de filmes à lista pessoal do usuário | UC15 | Implementada (API) |
| Gerenciamento do backlog | Consulta, alteração e remoção de filmes da lista pessoal | UC15 a UC17 | Parcial: consulta e alteração; remoção pendente |
| Status dos filmes | Classificação como Quero assistir, Assistido ou Abandonado | UC15, UC16, UC17 | Implementada (API) |
| Avaliação de filmes | Registro de nota e comentário pessoal | UC18 a UC23 | Implementada (API) |
| Relatórios | Informações consolidadas sobre o backlog do usuário | UC05 | Implementada |
| Exportação de relatório | Exportação ou impressão das informações do relatório | UC24 | Implementada (CSV) |
| API REST | Dados do sistema em JSON para consumo externo | — | Parcial: backlog, listas e relatório |

As 17 regras de negócio que detalham essas funcionalidades (por exemplo, nota inteira de 1 a 5 e remoção de lista sem apagar avaliações) estão no [DER](../modelagem/banco-de-dados/der.pdf), na seção de regras de negócio.

---

## 6. Requisitos não funcionais


| Requisito | Descrição |
| --- | --- |
| Desempenho | Resposta em tempo adequado, preferencialmente em até 2 segundos em condições normais de uso |
| Segurança | Senhas guardadas com hash, credenciais e chaves de API em variáveis de ambiente e HTTPS em produção |
| Usabilidade | Interface intuitiva, responsiva e adaptável a computadores e dispositivos móveis |
| Disponibilidade | Sistema disponível durante o período de uso, com mensagens adequadas caso a API do TMDB esteja fora do ar |

Como a arquitetura atende cada um desses requisitos está na seção 6 de [`arquitetura.md`](../arquitetura/arquitetura.md).

---

## 7. Restrições e premissas


**Restrições:**

| Restrição | Descrição |
| --- | --- |
| Tecnologia | Python e Django, com Django REST Framework, Django Templates, MySQL em produção e SQLite no desenvolvimento |
| Fonte de dados | TMDB API v3, chamada só pelo back-end para não expor o token |
| Licença | Uso exclusivamente acadêmico |
| Atribuição | Exibir que o produto usa a API do TMDB, mas não é endossado nem certificado por ele |
| Uso de IA | Política do semáforo pedagógico da disciplina, com Declaração de uso no README |
| Prazo | _a definir pelo grupo_ (datas de entrega das fases) |

**Premissas:**

- A API do TMDB está disponível na maior parte do tempo; se falhar, a página mostra uma mensagem e o catálogo local continua funcionando.
- Cada usuário vê e altera apenas os próprios dados; o Administrador mantém o catálogo e as categorias (DER, regra RN-16).

---

## 8. Escopo

**Dentro do escopo:** os 24 casos de uso do catálogo (UC01 a UC24), organizados em contas, busca e filtros, relatório, catálogo de filmes, categorias, listas pessoais, status, nota, comentário e exportação.

**Fora do escopo:** _a definir pelo grupo._

**Fases do projeto:**

| Fase | Entregas | Situação |
| --- | --- | --- |
| Fase 1 | Documentação, requisitos, casos de uso, arquitetura e modelagem (versão `0.1.0`, 05/10/2026) | Entregue |
| Fase 2 | Implementação, integração com o TMDB, publicação, SAST/DAST, testes e apresentação | Em andamento (versão `0.2.0`) |