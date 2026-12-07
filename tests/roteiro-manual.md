# Roteiro de teste manual do Reelbase

Este roteiro cobre os casos de uso UC01 a UC24 no site publicado. Quem executar preenche as colunas **Obtido**, **Status** (OK ou Falhou) e **Responsável**, além do cabeçalho. Quando algo falhar, abra uma issue e anote o número na coluna Obtido.

| Item | Preenchimento |
| --- | --- |
| URL testada | https://projetoreelbase-production.up.railway.app/ |
| Data da execução | |
| Commit da `main` no deploy | |
| Navegador e dispositivo | |
| Contas usadas | `demo_ana`, `demo_bruno`, `demo_admin` (criadas pelo `popular_demo`) e uma conta nova |

## Contas e acesso

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M01 | UC01 | Em **Criar conta**, cadastrar um usuário novo com e-mail e senha válidos | Conta criada e usuário conectado | | | |
| M02 | UC01 | Tentar criar outra conta com o mesmo e-mail | Mensagem de erro no campo e-mail; nenhuma conta criada | | | |
| M03 | UC02 | Sair e entrar de novo usando o **e-mail** no lugar do usuário | Login aceito, catálogo exibido | | | |
| M04 | UC02 | Entrar com senha errada | Mensagem de erro, continua na tela de login | | | |
| M05 | UC02 | Abrir `/filmes/` sem estar logado | Redireciona para a tela de login | | | |

## Catálogo, busca e filtros

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M06 | UC03 | Com `demo_ana`, buscar "cidade" no campo Título | Só aparece "Cidade de Deus" | | | |
| M07 | UC04 | Filtrar por gênero Drama e depois por ano 1998 | Resultados coerentes com cada filtro e contagem atualizada | | | |
| M08 | UC04 | Filtrar por nota média mínima 4 | Só filmes com média igual ou maior que 4 | | | |
| M09 | UC03 | Buscar um título que não existe | Estado vazio com opção de limpar filtros ou descobrir no TMDB | | | |
| M10 | UC03 | Abrir o detalhe de um filme | Pôster (ou capa sem pôster), sinopse, gêneros, ano, duração e nota média | | | |

## Catálogo: administração

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M11 | UC06 | Com `demo_admin`, cadastrar um filme em **Cadastrar filme** com pôster JPG de até 2 MB | Filme aparece no catálogo com o pôster | | | |
| M12 | UC06 | Repetir o cadastro com o mesmo título e ano | Erro de duplicidade; nenhum filme novo | | | |
| M13 | UC06 | Em **Descobrir**, buscar um filme no TMDB e usar **Adicionar ao catálogo** | Filme importado com pôster, gêneros e duração do TMDB | | | |
| M14 | UC07 | Remover do catálogo o filme criado em M11, confirmando na tela de confirmação | Filme some do catálogo | | | |
| M15 | UC07 | Com `demo_ana` (sem permissão), tentar abrir a URL de remoção de um filme | Acesso negado (403) | | | |
| M16 | UC08 | Em **Categorias**, criar o gênero "Documentário" | Gênero aparece na lista e no filtro do catálogo | | | |
| M17 | UC09 | Renomear o gênero criado | Novo nome aparece no filtro do catálogo | | | |
| M18 | UC10 | Remover o gênero criado | Tela de confirmação mostra quantos filmes usam o gênero; depois ele some | | | |

## Listas pessoais

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M19 | UC11 | Em **Minhas listas**, criar a lista "Teste manual" | Lista criada e vazia | | | |
| M20 | UC11 | Criar outra lista com o mesmo nome (maiúsculas diferentes) | Erro de nome repetido | | | |
| M21 | UC13 | No detalhe de um filme, adicioná-lo a "Teste manual" e "Favoritos" | Filme aparece nas duas listas | | | |
| M22 | UC14 | Na lista, usar **Remover da lista** | Filme sai da lista, mas continua no catálogo e no backlog | | | |
| M23 | UC12 | Excluir a lista "Teste manual" | Lista some; os filmes continuam no catálogo | | | |
| M24 | UC11 | Com `demo_bruno`, verificar que as listas da `demo_ana` não aparecem | Só as listas do próprio usuário | | | |

## Backlog: status, nota e comentário

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M25 | UC15 | Com `demo_ana`, em um filme fora do backlog, usar **Adicionar ao backlog** com status "Quero assistir" | Filme aparece em **Meu backlog** com o status | | | |
| M26 | UC16 | Trocar o status para "Assistido" | Status e data de atualização mudam | | | |
| M27 | UC18 | Dar nota 4 | Detalhe mostra "Sua nota: 4 de 5" e a média do filme muda | | | |
| M28 | UC19 | Alterar a nota para 5 | Nova nota e nova média | | | |
| M29 | UC20 | Usar **Remover nota** e confirmar | Nota some; status e comentário continuam | | | |
| M30 | UC21 | Escrever um comentário | Comentário aparece na seção Comentários com autor e data | | | |
| M31 | UC22 | Editar o comentário | Texto novo com a indicação "editado em" | | | |
| M32 | UC23 | Usar **Excluir comentário** e confirmar | Comentário some da seção | | | |
| M33 | UC17 | Remover o filme do backlog | Filme sai de **Meu backlog** | | | |
| M34 | UC21 | Tentar salvar um comentário com mais de 1000 caracteres | Mensagem de erro; nada é salvo | | | |

## Relatório

| ID | UC | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M35 | UC05 | Com `demo_ana`, abrir **Relatório** | Totais por status, nota média e comentários conferem com **Meu backlog** | | | |
| M36 | UC24 | Usar **Baixar CSV** e abrir no Excel ou LibreOffice | Acentos corretos, linhas de resumo e uma linha por filme | | | |
| M37 | UC05 | Com `demo_admin`, escolher outro usuário no seletor | Relatório do usuário escolhido | | | |

## API, erros e responsividade

| ID | Requisito | Passos | Esperado | Obtido | Status | Responsável |
| --- | --- | --- | --- | --- | --- | --- |
| M38 | API | Abrir `/api/docs/`, obter token em `POST /api/v1/token/` e usar **Authorize** | Swagger carrega e as rotas do backlog respondem 200 com o token | | | |
| M39 | API | Rodar a coleção Postman (`tests/postman/`) contra a produção | 32 requisições e 58 verificações sem falha | | | |
| M40 | Erros | Abrir `/pagina-que-nao-existe/` | Página 404 com a identidade do Reelbase | | | |
| M41 | TMDB | Em **Descobrir**, buscar um termo sem resultados | Mensagem clara, sem erro 500 | | | |
| M42 | Responsividade | Abrir catálogo, detalhe e relatório num celular (ou no modo dispositivo do navegador, 390 px) | Menu abre pelo botão Menu; nada corta ou sobrepõe | | | |
| M43 | HTTPS | Abrir `http://projetoreelbase-production.up.railway.app/` | Redireciona para `https://` | | | |
