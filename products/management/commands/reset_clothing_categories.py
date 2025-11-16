# products/management/commands/reset_clothing_categories.py

from django.core.management.base import BaseCommand
from products.models import Category


class Command(BaseCommand):
    help = "Полностью очищает категории и создаёт базовые категории для магазина одежды"

    def handle(self, *args, **options):
        clothing_categories = [
            "Футболки",
            "Худи и свитшоты",
            "Джинсы и брюки",
            "Платья и сарафаны",
            "Юбки",
            "Куртки и пальто",
            "Обувь",
            "Аксессуары",
        ]

        # ВНИМАНИЕ: это удалит все старые категории.
        # Если Product.category = ForeignKey(..., on_delete=CASCADE),
        # то удалятся и товары из этих категорий.
        self.stdout.write(self.style.WARNING(
            "Удаляю все существующие категории (старые 'принтеры/бумага' и т.п.)..."
        ))

        Category.objects.all().delete()

        self.stdout.write("Создаю новые категории для одежды...")
        for name in clothing_categories:
            Category.objects.create(name=name)

        total = Category.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f"Готово! Создано {total} категорий для одежды."
        ))