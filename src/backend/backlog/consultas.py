from django.db.models import Avg

from .models import Filme


def filtrar_catalogo(dados):
    """Aplica os filtros do catálogo (página e API) a partir de dados já validados."""
    filmes = Filme.objects.prefetch_related("generos").annotate(
        nota_media=Avg("itens_backlog__nota")
    )
    if dados.get("q"):
        filmes = filmes.filter(titulo__icontains=dados["q"])
    if dados.get("genero"):
        filmes = filmes.filter(generos=dados["genero"])
    if dados.get("ano"):
        filmes = filmes.filter(ano_lancamento=dados["ano"])
    if dados.get("avaliacao") is not None:
        filmes = filmes.filter(nota_media__gte=dados["avaliacao"])
    return filmes.order_by("titulo", "pk")
