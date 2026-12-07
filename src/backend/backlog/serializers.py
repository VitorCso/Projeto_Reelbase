from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Categoria, Filme, ItemBacklog, Lista


class ItemBacklogSerializer(serializers.ModelSerializer):
    filme = serializers.PrimaryKeyRelatedField(queryset=Filme.objects.all())

    class Meta:
        model = ItemBacklog
        fields = ["id", "filme", "status", "status_atualizado_em", "nota", "comentario"]
        read_only_fields = ["id", "status_atualizado_em"]

    def validate_status(self, value):
        if value not in dict(ItemBacklog.STATUS_CHOICES) and value is not None:
            raise serializers.ValidationError("Status deve ser Quero assistir, Assistido ou Abandonado.")
        return value

    def validate(self, attrs):
        filme = attrs.get("filme")
        usuario = self.context["request"].user
        if self.instance is None:
            if ItemBacklog.objects.filter(usuario=usuario, filme=filme).exists():
                raise serializers.ValidationError("Este filme já está no backlog do usuário.")
        elif filme is not None and filme != self.instance.filme:
            raise serializers.ValidationError(
                {"filme": "O filme de um item do backlog não pode ser trocado. Remova o item e crie outro."}
            )
        return attrs

    def create(self, validated_data):
        return ItemBacklog.objects.create(usuario=self.context["request"].user, **validated_data)


class VincularListasSerializer(serializers.Serializer):
    lista_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1, max_value=2**63 - 1),
        allow_empty=False,
    )


class VincularFilmeSerializer(serializers.Serializer):
    filme = serializers.IntegerField(min_value=1, max_value=2**63 - 1)


class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nome"]


class FilmeSerializer(serializers.ModelSerializer):
    generos = serializers.SlugRelatedField(many=True, read_only=True, slug_field="nome")
    imagem_url = serializers.SerializerMethodField(help_text="URL absoluta do pôster, ou null quando não há pôster.")
    nota_media = serializers.SerializerMethodField(help_text="Média das notas (1 a 5) dadas pelos usuários, ou null.")

    class Meta:
        model = Filme
        fields = [
            "id", "titulo", "ano_lancamento", "sinopse", "duracao",
            "generos", "imagem_url", "nota_media", "tmdb_id",
        ]

    @extend_schema_field(OpenApiTypes.URI)
    def get_imagem_url(self, filme):
        url = filme.imagem_url
        if not url:
            return None
        request = self.context.get("request")
        if url.startswith(("http://", "https://")) or request is None:
            return url
        return request.build_absolute_uri(url)

    @extend_schema_field(OpenApiTypes.FLOAT)
    def get_nota_media(self, filme):
        media = getattr(filme, "nota_media", None)
        return None if media is None else round(float(media), 1)


class ListaSerializer(serializers.ModelSerializer):
    filmes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Lista
        fields = ["id", "nome", "descricao", "filmes"]


class TokenEntradaSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Nome de usuário ou e-mail da conta.")
    password = serializers.CharField(write_only=True, trim_whitespace=False, style={"input_type": "password"})


class TokenSaidaSerializer(serializers.Serializer):
    token = serializers.CharField(help_text='Envie no header "Authorization: Token <token>".')


class RelatorioFilmeSerializer(serializers.Serializer):
    filme_id = serializers.IntegerField()
    titulo = serializers.CharField()
    ano_lancamento = serializers.IntegerField(allow_null=True)
    status = serializers.CharField(allow_null=True)
    nota = serializers.IntegerField(allow_null=True)
    comentario = serializers.CharField(allow_blank=True)
    status_atualizado_em = serializers.DateTimeField(allow_null=True)


class RelatorioSerializer(serializers.Serializer):
    totais_por_status = serializers.DictField(child=serializers.IntegerField())
    total = serializers.IntegerField()
    nota_media = serializers.FloatField(allow_null=True)
    total_comentarios = serializers.IntegerField()
    filmes = RelatorioFilmeSerializer(many=True)


class ErroSerializer(serializers.Serializer):
    detail = serializers.CharField()
