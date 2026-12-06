from django.urls import path

from .views import (
    BacklogDetailView,
    BacklogListCreateView,
    BacklogReportExportView,
    FilmeListasView,
    ListaFilmeDetailView,
    ListaFilmesView,
)


urlpatterns = [
    path("backlog/", BacklogListCreateView.as_view(), name="backlog-list"),
    path("backlog/<int:pk>/", BacklogDetailView.as_view(), name="backlog-detail"),
    path("relatorios/exportar/", BacklogReportExportView.as_view(), name="relatorio-exportar"),
    path("filmes/<int:filme_id>/listas/", FilmeListasView.as_view(), name="filme-listas"),
    path("listas/<int:lista_id>/filmes/", ListaFilmesView.as_view(), name="lista-filmes"),
    path("listas/<int:lista_id>/filmes/<int:filme_id>/", ListaFilmeDetailView.as_view(), name="lista-filme-detail"),
]
