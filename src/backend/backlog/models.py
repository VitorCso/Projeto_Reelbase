from django.conf import settings
from django.core.validators import MaxLengthValidator, MaxValueValidator, MinValueValidator
from django.db import models


class TipoCategoria(models.Model):
    GENERO = "Gênero"
    nome = models.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.nome


class Categoria(models.Model):
    nome = models.CharField(max_length=60)
    tipo = models.ForeignKey(TipoCategoria, on_delete=models.CASCADE)

    class Meta:
        ordering = ["nome", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["tipo", "nome"], name="categoria_nome_por_tipo"),
        ]

    def __str__(self):
        return self.nome


class Filme(models.Model):
    titulo = models.CharField(max_length=255)
    ano_lancamento = models.PositiveSmallIntegerField(null=True, blank=True)
    tmdb_id = models.PositiveBigIntegerField(null=True, blank=True, unique=True)
    sinopse = models.TextField(blank=True)
    duracao = models.PositiveSmallIntegerField(null=True, blank=True)
    poster = models.ImageField(upload_to="posteres/", blank=True)
    poster_tmdb = models.URLField(max_length=300, blank=True, default="")
    generos = models.ManyToManyField(
        Categoria, blank=True, limit_choices_to={"tipo__nome": TipoCategoria.GENERO}
    )
    chave_cadastro = models.CharField(max_length=64, unique=True, null=True, editable=False)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return self.titulo

    @property
    def imagem_url(self):
        """Pôster enviado tem prioridade; senão, usa o pôster do TMDB."""
        if self.poster:
            return self.poster.url
        return self.poster_tmdb


class Lista(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listas")
    nome = models.CharField(max_length=60)
    descricao = models.CharField(max_length=300, blank=True, default="")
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
    nota = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comentario = models.TextField(blank=True, default="", validators=[MaxLengthValidator(1000)])
    comentado_em = models.DateTimeField(null=True, blank=True)
    comentario_editado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["usuario", "filme"], name="unico_backlog_por_usuario_filme"),
            models.CheckConstraint(
                condition=models.Q(nota__isnull=True) | models.Q(nota__gte=1, nota__lte=5),
                name="nota_entre_1_e_5",
            ),
        ]
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        from django.utils import timezone

        agora = timezone.now()
        anterior = None if self._state.adding else type(self).objects.filter(pk=self.pk).first()
        if anterior is None or self.status != anterior.status:
            self.status_atualizado_em = agora
        comentario_antes = anterior.comentario if anterior else ""
        if not self.comentario:
            self.comentado_em = self.comentario_editado_em = None
        elif not comentario_antes:
            self.comentado_em, self.comentario_editado_em = agora, None  # UC21: comentário novo
        elif self.comentario != comentario_antes:
            self.comentario_editado_em = agora  # UC22: guarda a data de edição
        super().save(*args, **kwargs)
