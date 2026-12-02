"""Serializador del modelo Product."""
from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    categoria_display = serializers.CharField(source="get_categoria_display", read_only=True)
    disponible = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ("id", "nombre", "precio", "stock", "categoria", "categoria_display", "disponible", "creado_en")
        read_only_fields = ("creado_en",)

    def get_disponible(self, obj) -> bool:
        return obj.stock > 0

    def validate_nombre(self, valor):
        valor = " ".join(valor.split())
        if len(valor) < 3:
            raise serializers.ValidationError("El nombre debe tener al menos 3 caracteres.")
        return valor