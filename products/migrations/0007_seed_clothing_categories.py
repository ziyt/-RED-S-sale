from django.db import migrations


def seed_clothing_categories(apps, schema_editor):
    Category = apps.get_model('products', 'Category')

    # 1) Чистим все старые категории (про принтеры и т.д.)
    Category.objects.all().delete()

    # 2) Создаём новые категории для одежды
    names = [
        "Футболки",
        "Худи и свитшоты",
        "Рубашки",
        "Платья",
        "Юбки",
        "Брюки и джоггеры",
        "Верхняя одежда",
        "Обувь",
        "Аксессуары",
    ]

    for name in names:
        Category.objects.create(name=name)


class Migration(migrations.Migration):

    # ВАЖНО: dependencies оставь такие, какие Django сгенерировал.
    # Они уже будут тут после makemigrations --empty.
    dependencies = [
        ('products', '0006_alter_product_brand_alter_product_color_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_clothing_categories),
    ]