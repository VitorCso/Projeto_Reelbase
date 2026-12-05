from rest_framework import serializers

from .models import ItemBacklog


class ItemBacklogSerializer(serializers.ModelSerializer):
    filme = serializers.PrimaryKeyRelatedField(read_only=False, queryset=ItemBacklog._meta.get_field("filme").remote_field.model.objects.all())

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
        if self.instance is None and ItemBacklog.objects.filter(usuario=usuario, filme=filme).exists():
            raise serializers.ValidationError("Este filme já está no backlog do usuário.")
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
