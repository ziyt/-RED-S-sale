# products/views.py

from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .models import Product, Category


# ====== СТРАНИЦА СПИСКА ТОВАРОВ ======

@login_required
def product_list(request):
    qs = Product.objects.select_related("category").all()

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(sku__icontains=q)
        )

    category_id = request.GET.get("category")
    if category_id:
        qs = qs.filter(category_id=category_id)

    categories = Category.objects.all().order_by("name")
    products = qs.order_by("name")

    return render(
        request,
        "products/product_list.html",
        {
            "products": products,
            "categories": categories,
        },
    )


# ====== API: ДЕТАЛИ ТОВАРА ======

@login_required
@require_GET
def product_detail_api(request, pk):
    """
    Вернуть данные товара для заполнения модалки.
    """
    product = get_object_or_404(Product, pk=pk)

    image_url = ""
    if hasattr(product, "image") and product.image:
        try:
            image_url = product.image.url
        except ValueError:
            image_url = ""

    # безопасно берём описание, даже если поля нет
    description = getattr(product, "description", "")

    data = {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "category_id": product.category_id,
        "price": float(product.price) if product.price is not None else None,
        "stock": product.stock,
        "description": description,
        "is_active": product.is_active,
        "image_url": image_url,
    }
    return JsonResponse(data)


# ====== ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ СОХРАНЕНИЯ ======

def _save_product_from_request(request, pk=None):
    """
    Одинаковая логика для create/update.
    Работает с FormData из твоего JS.
    """
    if pk is not None:
        product = get_object_or_404(Product, pk=pk)
    else:
        product = Product()

    # Название (обязательно)
    name = (request.POST.get("name") or "").strip()
    if not name:
        return HttpResponseBadRequest("Название обязательно")
    product.name = name

    # SKU
    product.sku = (request.POST.get("sku") or "").strip()

    # Категория (id)
    category_id = request.POST.get("category")
    if category_id:
        try:
            product.category_id = int(category_id)
        except (TypeError, ValueError):
            return HttpResponseBadRequest("Некорректная категория")

    # Цена
    price_raw = (request.POST.get("price") or "").strip()
    if price_raw:
        try:
            price_raw = price_raw.replace(",", ".")
            product.price = Decimal(price_raw)
        except Exception:
            return HttpResponseBadRequest("Некорректное значение цены")

    # Остаток
    stock_raw = (request.POST.get("stock") or "").strip()
    if stock_raw:
        try:
            product.stock = int(stock_raw)
        except ValueError:
            return HttpResponseBadRequest("Некорректное значение остатка")

    # Описание — если в модели нет такого поля, просто пропустим
    desc = (request.POST.get("description") or "").strip()
    if hasattr(product, "description"):
        product.description = desc

    # Активен
    is_active_val = request.POST.get("is_active")
    product.is_active = not (is_active_val in ("off", "0", "false", "False"))

    # Картинка: если пришёл файл — обновляем
    if "image" in request.FILES:
        product.image = request.FILES["image"]

    product.save()

    image_url = ""
    if hasattr(product, "image") and product.image:
        try:
            image_url = product.image.url
        except ValueError:
            image_url = ""

    description = getattr(product, "description", "")

    data = {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "category_id": product.category_id,
        "price": float(product.price) if product.price is not None else None,
        "stock": product.stock,
        "description": description,
        "is_active": product.is_active,
        "image_url": image_url,
    }
    return JsonResponse(data)


# ====== API: СОЗДАНИЕ / ОБНОВЛЕНИЕ / УДАЛЕНИЕ ФОТО ======

@login_required
@require_POST
def product_create_api(request):
    return _save_product_from_request(request, pk=None)


@login_required
@require_POST
def product_update_api(request, pk):
    return _save_product_from_request(request, pk=pk)


@login_required
@require_POST
def product_image_delete_api(request, pk):
    """
    Удалить фото товара.
    """
    product = get_object_or_404(Product, pk=pk)

    if hasattr(product, "image") and product.image:
        product.image.delete(save=False)
        product.image = None
        product.save()

    return JsonResponse({"ok": True})