from django.db.models import Avg, Count, Q

from .models import ItemBacklog


def get_report_data(user):
    """Retorna os dados agregados e os filmes do backlog de um único usuário."""
    queryset = ItemBacklog.objects.filter(usuario=user).select_related("filme")
    aggregates = queryset.aggregate(
        nota_media=Avg("nota"),
        total_comentarios=Count("id", filter=~Q(comentario="")),
    )
    totais_por_status = {
        status: queryset.filter(status=status).count()
        for status, _ in ItemBacklog.STATUS_CHOICES
    }
    return {
        "totais_por_status": totais_por_status,
        "total": queryset.count(),
        "nota_media": aggregates["nota_media"],
        "total_comentarios": aggregates["total_comentarios"],
        "filmes": queryset,
    }
