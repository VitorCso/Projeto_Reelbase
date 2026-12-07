from django.urls import path

from . import api_v1


app_name = "v1"

urlpatterns = [
    path("token/", api_v1.TokenView.as_view(), name="token"),
    path("generos/", api_v1.GeneroListView.as_view(), name="genero-list"),
    path("filmes/", api_v1.FilmeListView.as_view(), name="filme-list"),
    path("filmes/<int:pk>/", api_v1.FilmeDetailView.as_view(), name="filme-detail"),
    path("filmes/<int:filme_id>/listas/", api_v1.FilmeListasV1View.as_view(), name="filme-listas"),
    path("backlog/", api_v1.BacklogV1ListCreateView.as_view(), name="backlog-list"),
    path("backlog/<int:pk>/", api_v1.BacklogV1DetailView.as_view(), name="backlog-detail"),
    path("listas/", api_v1.ListaListView.as_view(), name="lista-list"),
    path("listas/<int:lista_id>/filmes/", api_v1.ListaFilmesV1View.as_view(), name="lista-filmes"),
    path("listas/<int:lista_id>/filmes/<int:filme_id>/", api_v1.ListaFilmeDetailV1View.as_view(), name="lista-filme-detail"),
    path("relatorio/", api_v1.RelatorioView.as_view(), name="relatorio"),
    path("relatorio/csv/", api_v1.RelatorioCsvView.as_view(), name="relatorio-csv"),
]
