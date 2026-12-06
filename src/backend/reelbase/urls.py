from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from .media import poster
from backlog.paginas import (
    BacklogRemoverView,
    BacklogSalvarView,
    CatalogoView,
    FilmeDetalheView,
    FilmeNovoView,
    MeuBacklogView,
    RelatorioView,
)


urlpatterns = [
    path("", TemplateView.as_view(template_name="inicio.html"), name="inicio"),
    path("admin/", admin.site.urls),
    path("api/", include("backlog.urls")),
    path("conta/", include("contas.urls")),
    path("filmes/", CatalogoView.as_view(), name="catalogo"),
    path("filmes/novo/", FilmeNovoView.as_view(), name="filme-novo"),
    path("filmes/<int:pk>/", FilmeDetalheView.as_view(), name="filme-detalhe"),
    path("filmes/<int:pk>/backlog/", BacklogSalvarView.as_view(), name="filme-backlog-salvar"),
    path("filmes/<int:pk>/backlog/remover/", BacklogRemoverView.as_view(), name="filme-backlog-remover"),
    path("backlog/", MeuBacklogView.as_view(), name="meu-backlog"),
    path("relatorio/", RelatorioView.as_view(), name="relatorio"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns.append(path("media/posteres/<str:nome>", poster))
