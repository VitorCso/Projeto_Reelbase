from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import CatalogoFiltroForm, FilmeForm
from .models import Filme, ItemBacklog
from .reports import get_report_data


class CatalogoView(LoginRequiredMixin, ListView):
    template_name = "backlog/catalogo.html"
    context_object_name = "filmes"
    paginate_by = 20

    def get_queryset(self):
        self.filtros = CatalogoFiltroForm(self.request.GET)
        self.filtros.is_valid()
        dados = self.filtros.cleaned_data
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        consulta = self.request.GET.copy()
        consulta.pop("page", None)
        return {**context, "filtros": self.filtros, "consulta": consulta.urlencode()}


class FilmeDetalheView(LoginRequiredMixin, DetailView):
    context_object_name = "filme"
    queryset = Filme.objects.prefetch_related("generos").annotate(
        nota_media=Avg("itens_backlog__nota")
    )
    template_name = "backlog/filme.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["item"] = ItemBacklog.objects.filter(usuario=self.request.user, filme=self.object).first()
        return context


class FilmeNovoView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = FilmeForm
    template_name = "backlog/filme_novo.html"

    def test_func(self):
        usuario = self.request.user
        return usuario.is_staff and usuario.has_perm("backlog.add_filme")

    def get_success_url(self):
        return reverse("filme-detalhe", args=[self.object.pk])

    def form_valid(self, form):
        try:
            with transaction.atomic():
                resposta = super().form_valid(form)
        except IntegrityError:
            form.add_error("titulo", "Já existe um filme com este título e ano.")
            return self.form_invalid(form)
        messages.success(self.request, "Filme cadastrado e disponível na busca.")
        return resposta


class RelatorioView(LoginRequiredMixin, TemplateView):
    template_name = "backlog/relatorio.html"

    def get_context_data(self, **kwargs):
        usuario = self.request.user
        pode_consultar = usuario.is_staff and usuario.has_perm("backlog.view_itembacklog")
        usuario_id = self.request.GET.get("usuario")
        if usuario_id and usuario_id != str(usuario.pk):
            if not pode_consultar:
                raise PermissionDenied
            if not usuario_id.isascii() or not usuario_id.isdecimal() or len(usuario_id) > 19:
                raise PermissionDenied
            usuario = get_object_or_404(get_user_model(), pk=int(usuario_id))

        dados = get_report_data(usuario)
        grupos = {status: [] for status, _ in ItemBacklog.STATUS_CHOICES}
        grupos["Sem status"] = []
        for item in dados["filmes"]:
            grupos.get(item.status, grupos["Sem status"]).append(item)
        return {
            **super().get_context_data(**kwargs),
            "relatorio": dados,
            "grupos": grupos,
            "titular": usuario,
            "proprio": usuario == self.request.user,
            "usuarios": get_user_model().objects.order_by("username") if pode_consultar else [],
        }
