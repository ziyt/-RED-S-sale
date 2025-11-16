# sales/models.py
from decimal import Decimal

from django.db import models
from products.models import Product


class Sale(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    customer_name = models.CharField("Имя клиента", max_length=255, blank=True)
    customer_phone = models.CharField("Телефон", max_length=50, blank=True)
    customer_email = models.EmailField("E-mail", blank=True)

    # Сумма без НДС (по строкам)
    subtotal = models.DecimalField(
        "Сумма без НДС",
        max_digits=12,
        decimal_places=2,
        default=0
    )
    # Сумма НДС (20%)
    vat_amount = models.DecimalField(
        "НДС (20%)",
        max_digits=12,
        decimal_places=2,
        default=0
    )
    # Итоговая сумма с НДС
    total = models.DecimalField(
        "Итоговая сумма с НДС",
        max_digits=12,
        decimal_places=2,
        default=0
    )
    # Чистая прибыль (без НДС): subtotal - себестоимость
    profit = models.DecimalField(
        "Чистая прибыль",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return f"Чек #{self.pk} от {self.created_at:%d.%m.%Y}"


class SaleItem(models.Model):
    sale = models.ForeignKey(
        Sale,
        related_name="items",
        on_delete=models.CASCADE,
        verbose_name="Чек",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        verbose_name="Товар",
    )
    quantity = models.PositiveIntegerField("Количество", default=1)

    # Сумма по строке БЕЗ НДС
    line_total = models.DecimalField(
        "Сумма по строке без НДС",
        max_digits=12,
        decimal_places=2,
    )

    def __str__(self):
        return f"{self.product} x {self.quantity}"