from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View

from .forms import CategoriaForm
from .models import Categoria, Filme


class AdminCategoriasMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Categorias são mantidas só pelo administrador (UC08 a UC10)."""

    raise_exception = True

    def has_permission(self):
        return self.request.user.is_staff and super().has_permission()


def salvar(form):
    try:
        with transaction.atomic():
            return form.save()
    except IntegrityError:
        form.add_error("nome", "Já existe uma categoria com esse nome neste tipo.")
        return None


class CategoriasView(AdminCategoriasMixin, View):
    """UC08: lista as categorias e cria uma nova."""

    permission_required = ("backlog.view_categoria", "backlog.add_categoria")
    template_name = "categorias/categorias.html"

    def contexto(self, form):
        categorias = Categoria.objects.select_related("tipo").annotate(total_filmes=Count("filme")).order_by(
            "tipo__nome", "nome"
        )
        return {"categorias": categorias, "form": form}

    def get(self, request):
        return render(request, self.template_name, self.contexto(CategoriaForm()))

    def post(self, request):
        form = CategoriaForm(request.POST)
        categoria = salvar(form) if form.is_valid() else None
        if categoria is None:
            return render(request, self.template_name, self.contexto(form), status=400)
        messages.success(request, f"Categoria \"{categoria.nome}\" criada.")
        return redirect("categorias")


class CategoriaEditarView(AdminCategoriasMixin, View):
    """UC09: altera nome ou tipo; os filmes ligados passam a mostrar o novo nome."""

    permission_required = "backlog.change_categoria"
    template_name = "categorias/categoria_editar.html"

    def get(self, request, pk):
        categoria = get_object_or_404(Categoria, pk=pk)
        return render(request, self.template_name, {"categoria": categoria, "form": CategoriaForm(instance=categoria)})

    def post(self, request, pk):
        categoria = get_object_or_404(Categoria, pk=pk)
        form = CategoriaForm(request.POST, instance=categoria)
        if not form.is_valid() or salvar(form) is None:
            return render(request, self.template_name, {"categoria": categoria, "form": form}, status=400)
        messages.success(request, "Categoria atualizada.")
        return redirect("categorias")


class CategoriaRemoverView(AdminCategoriasMixin, View):
    """UC10: confirma, avisa quais filmes ficam sem gênero e remove a categoria."""

    permission_required = "backlog.delete_categoria"

    def get(self, request, pk):
        categoria = get_object_or_404(Categoria, pk=pk)
        # Conta todos os gêneros de cada filme; contar depois de filtrar por esta categoria daria sempre 1.
        filmes = Filme.objects.filter(pk__in=categoria.filme_set.values("pk")).annotate(
            total_generos=Count("generos")
        ).order_by("titulo")
        total = filmes.count()
        sem_genero = [filme.titulo for filme in filmes if filme.total_generos == 1]
        texto = (f"{total} filme{'s' if total != 1 else ''} usa{'m' if total != 1 else ''} esta categoria. "
                 "Os filmes não serão excluídos, só deixarão de estar ligados a ela.")
        return render(request, "confirmar.html", {
            "titulo": f"Remover a categoria \"{categoria.nome}\"?",
            "texto": texto,
            "destaque": "Estes filmes vão ficar sem nenhum gênero:" if sem_genero else "",
            "itens": sem_genero,
            "acao": reverse("categoria-remover", args=[categoria.pk]),
            "botao": "Remover categoria",
            "cancelar": reverse("categorias"),
        })

    def post(self, request, pk):
        categoria = get_object_or_404(Categoria, pk=pk)
        nome = categoria.nome
        with transaction.atomic():
            categoria.delete()
        messages.success(request, f"Categoria \"{nome}\" removida.")
        return redirect("categorias")
