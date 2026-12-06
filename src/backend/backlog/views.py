import csv
from collections.abc import Mapping

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.db import transaction
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import Filme, ItemBacklog, Lista
from .reports import get_report_data
from .serializers import ItemBacklogSerializer, VincularFilmeSerializer, VincularListasSerializer


class BacklogListCreateView(generics.ListCreateAPIView):
    serializer_class = ItemBacklogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ItemBacklog.objects.filter(usuario=self.request.user).select_related("filme")


class BacklogDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ItemBacklogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ItemBacklog.objects.filter(usuario=self.request.user).select_related("filme")


class BacklogReportExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = get_report_data(request.user)
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="relatorio-backlog.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow([
            "tipo", "status", "total", "nota_media", "total_comentarios",
            "filme_id", "titulo", "ano_lancamento", "tmdb_id", "nota",
            "comentario", "status_atualizado_em",
        ])
        for status, total in data["totais_por_status"].items():
            writer.writerow([
                "resumo", status, total, data["nota_media"] or "",
                data["total_comentarios"], "", "", "", "", "", "", "",
            ])
        writer.writerow([
            "resumo", "Total", data["total"], data["nota_media"] or "",
            data["total_comentarios"], "", "", "", "", "", "", "",
        ])
        for item in data["filmes"]:
            writer.writerow([
                "filme", item.status or "", "", "", "", item.filme_id,
                item.filme.titulo, item.filme.ano_lancamento or "",
                item.filme.tmdb_id or "", item.nota or "", item.comentario,
                item.status_atualizado_em.isoformat() if item.status_atualizado_em else "",
            ])
        return response


class FilmeListasView(APIView):
    """Vincula um filme a várias listas do usuário em uma operação atômica."""

    permission_classes = [IsAuthenticated]

    def post(self, request, filme_id):
        filme = get_object_or_404(Filme, pk=filme_id)
        dados = request.data
        if isinstance(dados, Mapping) and "lista_ids" not in dados and "listas" in dados:
            dados = {"lista_ids": dados["listas"]}
        entrada = VincularListasSerializer(data=dados)
        entrada.is_valid(raise_exception=True)
        ids_unicos = set(entrada.validated_data["lista_ids"])
        listas = list(Lista.objects.filter(usuario=request.user, pk__in=ids_unicos))
        if len(listas) != len(ids_unicos):
            return Response({"detail": "Todas as listas devem existir e pertencer ao usuário."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            filme.listas.add(*listas)
        return Response({"filme": filme.id, "listas": [lista.id for lista in listas]}, status=status.HTTP_200_OK)


class ListaFilmesView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lista_id):
        lista = get_object_or_404(Lista, pk=lista_id, usuario=request.user)
        entrada = VincularFilmeSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        filme = get_object_or_404(Filme, pk=entrada.validated_data["filme"])
        with transaction.atomic():
            lista.filmes.add(filme)
        return Response({"lista": lista.id, "filme": filme.id}, status=status.HTTP_200_OK)


class ListaFilmeDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, lista_id, filme_id):
        lista = get_object_or_404(Lista, pk=lista_id, usuario=request.user)
        filme = get_object_or_404(Filme, pk=filme_id)
        lista.filmes.remove(filme)
        return Response(status=status.HTTP_204_NO_CONTENT)
