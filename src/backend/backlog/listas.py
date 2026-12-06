from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View
from django.views.generic import DetailView

from .forms import AdicionarAListasForm, ListaForm
from .models import Filme, ItemBacklog, Lista


class MinhasListasView(LoginRequiredMixin, View):
    """UC11: mostra as listas do usuário e cria uma lista nova."""

    template_name = "listas/minhas_listas.html"

    def contexto(self, form):
        listas = Lista.objects.filter(usuario=self.request.user).prefetch_related("filmes")
        return {"listas": listas, "form": form}

    def get(self, request):
        return render(request, self.template_name, self.contexto(ListaForm(usuario=request.user)))

    def post(self, request):
        form = ListaForm(request.POST, usuario=request.user)
        if not form.is_valid():
            return render(request, self.template_name, self.contexto(form), status=400)
        try:
            with transaction.atomic():
                lista = form.save()
        except IntegrityError:
            form.add_error("nome", "Você já tem uma lista com esse nome.")
            return render(request, self.template_name, self.contexto(form), status=400)
        messages.success(request, f"Lista \"{lista.nome}\" criada.")
        return redirect("lista-detalhe", pk=lista.pk)


class ListaDoUsuarioMixin(LoginRequiredMixin):
    """Só o dono enxerga a lista; para qualquer outra conta ela não existe (404)."""

    def get_lista(self, pk):
        return get_object_or_404(Lista, pk=pk, usuario=self.request.user)


class ListaDetalheView(ListaDoUsuarioMixin, DetailView):
    template_name = "listas/lista_detalhe.html"
    context_object_name = "lista"

    def get_object(self, queryset=None):
        return self.get_lista(self.kwargs["pk"])


class ListaExcluirView(ListaDoUsuarioMixin, View):
    """UC12: confirma e exclui a lista; status, notas e comentários não mudam."""

    def get(self, request, pk):
        lista = self.get_lista(pk)
        total = lista.filmes.count()
        return render(request, "confirmar.html", {
            "titulo": f"Excluir a lista \"{lista.nome}\"?",
            "texto": f"A lista tem {total} filme{'s' if total != 1 else ''}. Os filmes continuam no catálogo "
                     "e o seu backlog não muda.",
            "acao": reverse("lista-excluir", args=[lista.pk]),
            "botao": "Excluir lista",
            "cancelar": reverse("lista-detalhe", args=[lista.pk]),
        })

    def post(self, request, pk):
        lista = self.get_lista(pk)
        nome = lista.nome
        lista.delete()
        messages.success(request, f"Lista \"{nome}\" excluída.")
        return redirect("minhas-listas")


class ListaRemoverFilmeView(ListaDoUsuarioMixin, View):
    """UC14: confirma e retira o filme da lista; o filme continua no catálogo e no backlog."""

    def get(self, request, pk, filme_pk):
        lista = self.get_lista(pk)
        filme = get_object_or_404(lista.filmes, pk=filme_pk)
        return render(request, "confirmar.html", {
            "titulo": f"Remover \"{filme.titulo}\" da lista \"{lista.nome}\"?",
            "texto": "O filme continua no catálogo e nas outras listas, com o mesmo status, nota e comentário.",
            "acao": reverse("lista-remover-filme", args=[lista.pk, filme.pk]),
            "botao": "Remover da lista",
            "cancelar": reverse("lista-detalhe", args=[lista.pk]),
        })

    def post(self, request, pk, filme_pk):
        lista = self.get_lista(pk)
        filme = get_object_or_404(lista.filmes, pk=filme_pk)
        lista.filmes.remove(filme)
        messages.success(request, f"\"{filme.titulo}\" removido da lista.")
        return redirect("lista-detalhe", pk=lista.pk)


class FilmeAdicionarListasView(LoginRequiredMixin, View):
    """UC13: inclui o filme em uma ou mais listas do usuário, sem duplicar."""

    http_method_names = ["post"]

    def post(self, request, pk):
        filme = get_object_or_404(Filme, pk=pk)
        form = AdicionarAListasForm(request.POST, usuario=request.user)
        if not form.is_valid():
            for erro in form.errors.get("listas", []):
                messages.error(request, erro)
            return redirect("filme-detalhe", pk=pk)
        escolhidas = list(form.cleaned_data["listas"])
        ja_tinham = [lista for lista in escolhidas if lista.filmes.filter(pk=filme.pk).exists()]
        novas = [lista for lista in escolhidas if lista not in ja_tinham]
        with transaction.atomic():
            for lista in novas:
                lista.filmes.add(filme)
        if novas:
            messages.success(request, "Filme adicionado a: " + ", ".join(lista.nome for lista in novas) + ".")
        if ja_tinham:
            messages.info(request, "O filme já estava em: " + ", ".join(lista.nome for lista in ja_tinham) + ".")
        return redirect("filme-detalhe", pk=pk)


class FilmeRemoverView(LoginRequiredMixin, UserPassesTestMixin, View):
    """UC07: o administrador confirma e remove o filme do catálogo, com todos os vínculos."""

    def test_func(self):
        usuario = self.request.user
        return usuario.is_staff and usuario.has_perm("backlog.delete_filme")

    def get(self, request, pk):
        filme = get_object_or_404(Filme, pk=pk)
        itens = ItemBacklog.objects.filter(filme=filme).count()
        listas = filme.listas.count()
        return render(request, "confirmar.html", {
            "titulo": f"Remover \"{filme.titulo}\" do catálogo?",
            "texto": f"{itens} registro{'s' if itens != 1 else ''} de backlog (status, nota e comentário) e "
                     f"{listas} vínculo{'s' if listas != 1 else ''} com listas de usuários também serão removidos. "
                     "Esta ação não pode ser desfeita.",
            "acao": reverse("filme-remover", args=[filme.pk]),
            "botao": "Remover filme",
            "cancelar": reverse("filme-detalhe", args=[filme.pk]),
        })

    def post(self, request, pk):
        filme = get_object_or_404(Filme, pk=pk)
        titulo = filme.titulo
        with transaction.atomic():
            filme.delete()
        messages.success(request, f"\"{titulo}\" removido do catálogo.")
        return redirect("catalogo")
