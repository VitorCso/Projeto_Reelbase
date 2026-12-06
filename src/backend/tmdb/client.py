"""Cliente da API do TMDB (v3), usado só pelo back-end.

O token fica na variável de ambiente TMDB_READ_ACCESS_TOKEN e nunca vai para o navegador.
Toda falha vira uma exceção TMDBErro com uma mensagem pronta para o usuário.
"""
import json
import re
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings

BASE_URL = "https://api.themoviedb.org/3"
POSTER_URL = "https://image.tmdb.org/t/p/w342"
CAMINHO_POSTER = re.compile(r"^/[A-Za-z0-9_-]+\.(jpg|jpeg|png)$")


class TMDBErro(Exception):
    mensagem = "Não foi possível consultar o TMDB agora. Tente de novo em alguns minutos."

    def __str__(self):
        return self.mensagem


class TMDBNaoConfigurado(TMDBErro):
    mensagem = "A busca no TMDB não está configurada neste ambiente."


class TMDBIndisponivel(TMDBErro):
    mensagem = "O TMDB não respondeu a tempo. Tente de novo em alguns minutos."


class TMDBLimite(TMDBErro):
    mensagem = "Muitas buscas no TMDB em pouco tempo. Aguarde alguns segundos e tente de novo."


class TMDBRespostaInvalida(TMDBErro):
    mensagem = "O TMDB devolveu uma resposta inesperada. Tente de novo mais tarde."


class TMDBNaoEncontrado(TMDBErro):
    mensagem = "Esse filme não foi encontrado no TMDB."


def _get(caminho, parametros):
    token = getattr(settings, "TMDB_READ_ACCESS_TOKEN", "")
    if not token:
        raise TMDBNaoConfigurado
    url = f"{BASE_URL}{caminho}?{urlencode(parametros)}"
    pedido = Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    try:
        with urlopen(pedido, timeout=settings.TMDB_TIMEOUT) as resposta:
            corpo = resposta.read()
    except HTTPError as erro:
        if erro.code == 429:
            raise TMDBLimite from erro
        if erro.code == 404:
            raise TMDBNaoEncontrado from erro
        if erro.code in (401, 403):
            raise TMDBNaoConfigurado from erro
        raise TMDBIndisponivel from erro
    except (URLError, socket.timeout, TimeoutError, ConnectionError) as erro:
        raise TMDBIndisponivel from erro
    try:
        dados = json.loads(corpo)
    except (ValueError, UnicodeDecodeError) as erro:
        raise TMDBRespostaInvalida from erro
    if not isinstance(dados, dict):
        raise TMDBRespostaInvalida
    return dados


def _ano(data):
    if isinstance(data, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", data):
        return int(data[:4])
    return None


def _poster(caminho):
    if isinstance(caminho, str) and CAMINHO_POSTER.match(caminho):
        return POSTER_URL + caminho
    return ""


def _filme(item):
    if not isinstance(item, dict) or not isinstance(item.get("id"), int) or not item.get("title"):
        raise TMDBRespostaInvalida
    return {
        "tmdb_id": item["id"],
        "titulo": str(item["title"])[:255],
        "ano": _ano(item.get("release_date")),
        "sinopse": str(item.get("overview") or ""),
        "poster_url": _poster(item.get("poster_path")),
        "nota_tmdb": item.get("vote_average") if isinstance(item.get("vote_average"), (int, float)) else None,
    }


def buscar_filmes(termo, pagina=1):
    """Busca filmes pelo título. Devolve (resultados, total_de_paginas)."""
    dados = _get("/search/movie", {
        "query": termo, "page": pagina, "language": "pt-BR", "include_adult": "false",
    })
    resultados = dados.get("results")
    if not isinstance(resultados, list):
        raise TMDBRespostaInvalida
    total = dados.get("total_pages") if isinstance(dados.get("total_pages"), int) else 1
    return [_filme(item) for item in resultados], max(total, 1)


def detalhes_filme(tmdb_id):
    """Dados completos de um filme, com duração e gêneros."""
    dados = _get(f"/movie/{int(tmdb_id)}", {"language": "pt-BR"})
    filme = _filme(dados)
    duracao = dados.get("runtime")
    filme["duracao"] = duracao if isinstance(duracao, int) and 0 < duracao < 32768 else None
    generos = dados.get("genres") if isinstance(dados.get("genres"), list) else []
    filme["generos"] = [str(g["name"])[:60] for g in generos if isinstance(g, dict) and g.get("name")]
    return filme
