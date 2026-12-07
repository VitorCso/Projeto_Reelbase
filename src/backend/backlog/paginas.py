from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import AdicionarAListasForm, CatalogoFiltroForm, FilmeForm, ItemBacklogForm, MeuBacklogFiltroForm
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


class InicioView(TemplateView):
    template_name = "inicio.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        destaques = Filme.objects.filter(poster__isnull=False).exclude(poster="").order_by("-pk")[:8]
        context["filmes_destaque"] = destaques
        if self.request.user.is_authenticated:
            context["continuar"] = (
                ItemBacklog.objects.filter(
                    usuario=self.request.user,
                    status=ItemBacklog.QUERO_ASSISTIR,
                ).select_related("filme").prefetch_related("filme__generos")[:8]
            )
        return context


class FilmeDetalheView(LoginRequiredMixin, DetailView):
    context_object_name = "filme"
    queryset = Filme.objects.prefetch_related("generos").annotate(
        nota_media=Avg("itens_backlog__nota")
    )
    template_name = "backlog/filme.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        item = ItemBacklog.objects.filter(usuario=self.request.user, filme=self.object).first()
        context["item"] = item
        context.setdefault("form", ItemBacklogForm(instance=item))
        usuario = self.request.user
        context["form_listas"] = AdicionarAListasForm(usuario=usuario)
        context["listas_do_filme"] = self.object.listas.filter(usuario=usuario)
        context["pode_remover"] = usuario.is_staff and usuario.has_perm("backlog.delete_filme")
        context["comentarios"] = (
            ItemBacklog.objects.filter(filme=self.object).exclude(comentario="")
            .select_related("usuario").order_by("-comentado_em", "-pk")
        )
        return context


class BacklogSalvarView(LoginRequiredMixin, View):
    """Adiciona o filme ao backlog do usuário ou altera status, nota e comentário."""

    http_method_names = ["post"]

    def post(self, request, pk):
        filme = get_object_or_404(Filme, pk=pk)
        item = ItemBacklog.objects.filter(usuario=request.user, filme=filme).first()
        novo = item is None
        form = ItemBacklogForm(request.POST, instance=item or ItemBacklog(usuario=request.user, filme=filme))
        if not form.is_valid():
            detalhe = FilmeDetalheView()
            detalhe.setup(request, pk=pk)
            detalhe.object = detalhe.get_object()
            contexto = detalhe.get_context_data(form=form)
            return render(request, detalhe.template_name, contexto, status=400)
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            messages.error(request, "Este filme já está no seu backlog. Atualize a página e tente de novo.")
            return redirect("filme-detalhe", pk=pk)
        messages.success(request, "Filme adicionado ao seu backlog." if novo else "Backlog atualizado.")
        return redirect("filme-detalhe", pk=pk)


class BacklogRemoverView(LoginRequiredMixin, View):
    """Remove o filme do backlog do usuário, com status, nota e comentário."""

    http_method_names = ["post"]

    def post(self, request, pk):
        filme = get_object_or_404(Filme, pk=pk)
        apagados, _ = ItemBacklog.objects.filter(usuario=request.user, filme=filme).delete()
        if apagados:
            messages.success(request, "Filme removido do seu backlog.")
        return redirect("filme-detalhe", pk=pk)


class MeuBacklogView(LoginRequiredMixin, ListView):
    template_name = "backlog/meu_backlog.html"
    context_object_name = "itens"
    paginate_by = 20

    def get_queryset(self):
        self.filtros = MeuBacklogFiltroForm(self.request.GET)
        itens = ItemBacklog.objects.filter(usuario=self.request.user).select_related("filme")
        if self.filtros.is_valid():
            status = self.filtros.cleaned_data.get("status")
            if status == "sem":
                itens = itens.filter(status__isnull=True)
            elif status:
                itens = itens.filter(status=status)
        return itens.order_by("filme__titulo", "pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        consulta = self.request.GET.copy()
        consulta.pop("page", None)
        return {**context, "filtros": self.filtros, "consulta": consulta.urlencode()}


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


class BacklogRemoverNotaView(LoginRequiredMixin, View):
    """UC20: confirma e remove só a nota do usuário."""

    def item(self, request, pk):
        return get_object_or_404(ItemBacklog, usuario=request.user, filme_id=pk, nota__isnull=False)

    def get(self, request, pk):
        item = self.item(request, pk)
        return render(request, "confirmar.html", {
            "titulo": f"Remover a sua nota de \"{item.filme.titulo}\"?",
            "texto": f"A sua nota {item.nota} de 5 será apagada. O status e o comentário continuam.",
            "acao": reverse("filme-nota-remover", args=[pk]),
            "botao": "Remover nota",
            "cancelar": reverse("filme-detalhe", args=[pk]),
        })

    def post(self, request, pk):
        item = self.item(request, pk)
        item.nota = None
        item.save()
        messages.success(request, "Nota removida.")
        return redirect("filme-detalhe", pk=pk)


class BacklogRemoverComentarioView(LoginRequiredMixin, View):
    """UC23: confirma e remove só o comentário do usuário."""

    def item(self, request, pk):
        return get_object_or_404(ItemBacklog.objects.exclude(comentario=""), usuario=request.user, filme_id=pk)

    def get(self, request, pk):
        item = self.item(request, pk)
        return render(request, "confirmar.html", {
            "titulo": f"Excluir o seu comentário sobre \"{item.filme.titulo}\"?",
            "texto": "O comentário será apagado. Depois você pode comentar de novo. O status e a nota continuam.",
            "acao": reverse("filme-comentario-remover", args=[pk]),
            "botao": "Excluir comentário",
            "cancelar": reverse("filme-detalhe", args=[pk]),
        })

    def post(self, request, pk):
        item = self.item(request, pk)
        item.comentario = ""
        item.save()
        messages.success(request, "Comentário excluído.")
        return redirect("filme-detalhe", pk=pk)
