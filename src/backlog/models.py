from django.conf import settings
from django.db import models


class Filme(models.Model):
    titulo = models.CharField(max_length=255)
    ano_lancamento = models.PositiveSmallIntegerField(null=True, blank=True)
    tmdb_id = models.PositiveBigIntegerField(null=True, blank=True, unique=True)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return self.titulo


class Lista(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listas")
    nome = models.CharField(max_length=100)
    filmes = models.ManyToManyField(Filme, related_name="listas", blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["usuario", "nome"], name="unica_lista_por_usuario_nome")]
        ordering = ["nome", "id"]

    def __str__(self):
        return self.nome


class ItemBacklog(models.Model):
    QUERO_ASSISTIR = "Quero assistir"
    ASSISTIDO = "Assistido"
    ABANDONADO = "Abandonado"
    STATUS_CHOICES = (
        (QUERO_ASSISTIR, QUERO_ASSISTIR),
        (ASSISTIDO, ASSISTIDO),
        (ABANDONADO, ABANDONADO),
    )

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="itens_backlog")
    filme = models.ForeignKey(Filme, on_delete=models.CASCADE, related_name="itens_backlog")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, null=True, blank=True)
    status_atualizado_em = models.DateTimeField(null=True, blank=True)
    nota = models.PositiveSmallIntegerField(null=True, blank=True)
    comentario = models.TextField(blank=True, default="")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["usuario", "filme"], name="unico_backlog_por_usuario_filme")]
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        if self._state.adding or (self.pk and self.status != type(self).objects.get(pk=self.pk).status):
            from django.utils import timezone

            self.status_atualizado_em = timezone.now()
        super().save(*args, **kwargs)
