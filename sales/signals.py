from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import SaleItem


@receiver(post_save, sender=SaleItem)
def recalc_total_on_save(sender, instance, **kwargs):
    sale = instance.sale
    # сумма по чеку = сумма всех строк
    total = sum(i.line_total for i in sale.items.all())
    sale.total = total
    sale.save(update_fields=["total"])


@receiver(post_delete, sender=SaleItem)
def recalc_total_on_delete(sender, instance, **kwargs):
    sale = instance.sale
    total = sum(i.line_total for i in sale.items.all())
    sale.total = total
    sale.save(update_fields=["total"])