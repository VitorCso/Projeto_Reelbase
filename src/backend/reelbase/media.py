from pathlib import Path

from django.http import FileResponse, Http404

from backlog.models import Filme


def poster(request, nome):
    tipo = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}.get(
        Path(nome).suffix.lower()
    )
    caminho = f"posteres/{nome}"
    if tipo is None or not Filme.objects.filter(poster=caminho).exists():
        raise Http404

    storage = Filme._meta.get_field("poster").storage
    try:
        arquivo = storage.open(caminho, "rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    return FileResponse(arquivo, content_type=tipo)
