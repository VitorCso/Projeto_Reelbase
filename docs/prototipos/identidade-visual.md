# Identidade visual do Reelbase

**Versão:** 1 · **Data:** 06/12/2026  
**Responsável:** _Raphael_  
**Base no código:** commit `b034a52` da `main`

O Reelbase usa um **tema escuro** com uma paleta de **quatro cores**, cada uma com um papel definido: fundo, detalhes, destaque ao passar o mouse e texto. Este documento registra a paleta, mostra um exemplo de aplicação, confere o contraste para acessibilidade e indica como as cores entram no CSS do front-end (`src/frontend/static/reelbase.css`).

Neste documento, **implementado** indica algo que já existe no repositório e **planejado** indica algo previsto para a Fase 2.

---

## 1. Paleta de cores

![Paleta de cores](images/paleta-de-cores.png)

Fonte editável: [`paleta-de-cores.drawio`](paleta-de-cores.drawio) · Vetor: [`paleta-de-cores.svg`](paleta-de-cores.svg)

| Cor | Hexadecimal | Uso | Situação |
| --- | --- | --- | --- |
| Preto | `#222831` | Plano de fundo | Planejado |
| Azul-marinho | `#2d4059` | Detalhes, como sombras nas letras e pôsteres de filmes | Planejado |
| Laranja | `#ff5722` | Hover (destaque ao passar o mouse) | Planejado |
| Branco | `#eeeeee` | Cor da fonte | Planejado |

---

## 2. Exemplo de aplicação

O exemplo de referência é um painel com **fundo preto**, **moldura azul-marinho** e **texto branco** centralizado (à esquerda na imagem da seção 1). À direita, a imagem mostra um botão no estado normal e no hover.

**Regras de uso:**

1. O preto é a cor de fundo de todas as páginas.
2. O branco é a cor de todo o texto corrido, dos títulos e dos rótulos de formulário.
3. O azul-marinho aparece em elementos de apoio: molduras, sombras nas letras e o fundo dos pôsteres.
4. O laranja aparece só em interação: botões e links quando o mouse passa por cima (e, de preferência, quando recebem foco pelo teclado).
