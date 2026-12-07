from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from .media import poster
from backlog.descobrir import DescobrirView, ImportarFilmeView
from backlog.categorias import CategoriaEditarView, CategoriaRemoverView, CategoriasView
from backlog.listas import (
    FilmeAdicionarListasView,
    FilmeRemoverView,
    ListaDetalheView,
    ListaExcluirView,
    ListaRemoverFilmeView,
    MinhasListasView,
)
from backlog.paginas import (
    BacklogRemoverComentarioView,
    BacklogRemoverNotaView,
    BacklogRemoverView,
    BacklogSalvarView,
    CatalogoView,
    FilmeDetalheView,
    FilmeNovoView,
    InicioView,
    MeuBacklogView,
    RelatorioView,
)


urlpatterns = [
    path("", InicioView.as_view(), name="inicio"),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/", include("backlog.urls_v1")),
    path("api/", include("backlog.urls")),
    path("conta/", include("contas.urls")),
    path("filmes/", CatalogoView.as_view(), name="catalogo"),
    path("filmes/novo/", FilmeNovoView.as_view(), name="filme-novo"),
    path("filmes/descobrir/", DescobrirView.as_view(), name="descobrir"),
    path("filmes/importar/", ImportarFilmeView.as_view(), name="filme-importar"),
    path("filmes/<int:pk>/", FilmeDetalheView.as_view(), name="filme-detalhe"),
    path("filmes/<int:pk>/backlog/", BacklogSalvarView.as_view(), name="filme-backlog-salvar"),
    path("filmes/<int:pk>/backlog/remover/", BacklogRemoverView.as_view(), name="filme-backlog-remover"),
    path("filmes/<int:pk>/nota/remover/", BacklogRemoverNotaView.as_view(), name="filme-nota-remover"),
    path("filmes/<int:pk>/comentario/remover/", BacklogRemoverComentarioView.as_view(), name="filme-comentario-remover"),
    path("backlog/", MeuBacklogView.as_view(), name="meu-backlog"),
    path("filmes/<int:pk>/listas/", FilmeAdicionarListasView.as_view(), name="filme-adicionar-listas"),
    path("filmes/<int:pk>/remover/", FilmeRemoverView.as_view(), name="filme-remover"),
    path("listas/", MinhasListasView.as_view(), name="minhas-listas"),
    path("categorias/", CategoriasView.as_view(), name="categorias"),
    path("categorias/<int:pk>/editar/", CategoriaEditarView.as_view(), name="categoria-editar"),
    path("categorias/<int:pk>/remover/", CategoriaRemoverView.as_view(), name="categoria-remover"),
    path("listas/<int:pk>/", ListaDetalheView.as_view(), name="lista-detalhe"),
    path("listas/<int:pk>/excluir/", ListaExcluirView.as_view(), name="lista-excluir"),
    path("listas/<int:pk>/filmes/<int:filme_pk>/remover/", ListaRemoverFilmeView.as_view(), name="lista-remover-filme"),
    path("relatorio/", RelatorioView.as_view(), name="relatorio"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns.append(path("media/posteres/<str:nome>", poster))
