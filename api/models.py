"""Modelo del servicio de productos de la florería."""
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    class Categoria(models.TextChoices):
        RAMOS = "ramos", "Ramos"
        ARREGLOS = "arreglos", "Arreglos florales"
        PLANTAS = "plantas", "Plantas"
        CORONAS = "coronas", "Coronas"
        ACCESORIOS = "accesorios", "Accesorios"

    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.50"))])
    stock = models.PositiveIntegerField(default=0)
    categoria = models.CharField(max_length=20, choices=Categoria.choices, default=Categoria.RAMOS)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "producto"
        verbose_name_plural = "productos"

    def __str__(self):
        return f"{self.nombre} (S/ {self.precio})"