from hashlib import sha256

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views import View

from tmdb.client import TMDBErro, buscar_filmes, detalhes_filme

from .models import Categoria, Filme, TipoCategoria


def chave_cadastro(titulo, ano):
    """Mesma regra do cadastro manual: título + ano identificam o filme."""
    return sha256(f"{ano}:{titulo.casefold()}".encode()).hexdigest()


class DescobrirView(LoginRequiredMixin, View):
    """Busca filmes no TMDB e marca os que já estão no catálogo do Reelbase."""

    template_name = "backlog/descobrir.html"

    def get(self, request):
        termo = request.GET.get("q", "").strip()[:100]
        try:
            pagina = max(1, min(int(request.GET.get("page", 1)), 500))
        except ValueError:
            pagina = 1
        contexto = {"termo": termo, "resultados": [], "pagina": pagina, "total_paginas": 1, "erro": ""}
        if termo:
            try:
                resultados, total = buscar_filmes(termo, pagina)
            except TMDBErro as erro:
                contexto["erro"] = str(erro)
            else:
                no_catalogo = dict(
                    Filme.objects.filter(tmdb_id__in=[r["tmdb_id"] for r in resultados]).values_list("tmdb_id", "pk")
                )
                for resultado in resultados:
                    resultado["filme_pk"] = no_catalogo.get(resultado["tmdb_id"])
                contexto.update(resultados=resultados, total_paginas=min(total, 500))
        return render(request, self.template_name, contexto)


class ImportarFilmeView(LoginRequiredMixin, View):
    """Traz um filme do TMDB para o catálogo, sem duplicar, e abre a página dele."""

    http_method_names = ["post"]

    def post(self, request):
        try:
            tmdb_id = int(request.POST.get("tmdb_id", ""))
        except ValueError:
            messages.error(request, "Filme inválido.")
            return redirect("descobrir")
        existente = Filme.objects.filter(tmdb_id=tmdb_id).first()
        if existente:
            return redirect("filme-detalhe", pk=existente.pk)
        try:
            dados = detalhes_filme(tmdb_id)
        except TMDBErro as erro:
            messages.error(request, str(erro))
            return redirect("descobrir")
        try:
            filme = self.gravar(dados)
        except IntegrityError:
            # Outra pessoa importou o mesmo filme ao mesmo tempo.
            filme = Filme.objects.filter(tmdb_id=tmdb_id).first()
            if filme is None:
                messages.error(request, "Não foi possível adicionar o filme. Tente de novo.")
                return redirect("descobrir")
        messages.success(request, f"\"{filme.titulo}\" está no catálogo. Agora você pode adicioná-lo ao seu backlog.")
        return redirect("filme-detalhe", pk=filme.pk)

    @staticmethod
    @transaction.atomic
    def gravar(dados):
        chave = chave_cadastro(dados["titulo"], dados["ano"]) if dados["ano"] else None
        manual = Filme.objects.filter(chave_cadastro=chave, tmdb_id__isnull=True).first() if chave else None
        if manual:
            # Já existe um filme com o mesmo título e ano cadastrado à mão: liga ele ao TMDB.
            manual.tmdb_id = dados["tmdb_id"]
            if not manual.poster and not manual.poster_tmdb:
                manual.poster_tmdb = dados["poster_url"]
            manual.save(update_fields=["tmdb_id", "poster_tmdb"])
            return manual
        if chave and Filme.objects.filter(chave_cadastro=chave).exists():
            chave = None  # título e ano iguais a outro filme do TMDB: grava sem a chave
        filme = Filme.objects.create(
            titulo=dados["titulo"], ano_lancamento=dados["ano"], sinopse=dados["sinopse"],
            duracao=dados.get("duracao"), poster_tmdb=dados["poster_url"], tmdb_id=dados["tmdb_id"],
            chave_cadastro=chave,
        )
        tipo = TipoCategoria.objects.get_or_create(nome=TipoCategoria.GENERO)[0]
        for nome in dados.get("generos", []):
            categoria = Categoria.objects.filter(tipo=tipo, nome__iexact=nome).first()
            if categoria is None:
                categoria = Categoria.objects.create(tipo=tipo, nome=nome)
            filme.generos.add(categoria)
        return filme
