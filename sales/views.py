# sales/views.py
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from products.models import Product
from .models import Sale, SaleItem


VAT_RATE = Decimal("0.20")  # 20% НДС


@login_required
def checkout(request):
    products = Product.objects.filter(is_active=True)

    if request.method == "POST":
        customer_name = request.POST.get("customer_name") or ""
        customer_phone = request.POST.get("customer_phone") or ""
        customer_email = request.POST.get("customer_email") or ""

        product_ids = request.POST.getlist("product_id")
        quantities = request.POST.getlist("quantity")

        items_data = []
        for pid, qty in zip(product_ids, quantities):
            if not pid:
                continue
            try:
                qty_int = int(qty)
            except (TypeError, ValueError):
                qty_int = 1
            if qty_int <= 0:
                continue
            items_data.append((pid, qty_int))

        if not items_data:
            messages.error(request, "Добавьте хотя бы один товар в чек.")
            return redirect("sales:checkout")

        sale = Sale.objects.create(
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
        )

        from decimal import Decimal as D
        subtotal = D("0.00")   # сумма без НДС
        cost_total = D("0.00") # себестоимость

        for pid, qty in items_data:
            product = get_object_or_404(Product, pk=pid)

            if product.stock < qty:
                messages.error(
                    request,
                    f"Недостаточно остатка для товара «{product.name}». "
                    f"Доступно: {product.stock}",
                )
                sale.delete()
                return redirect("sales:checkout")

            # считаем сумму по строке БЕЗ НДС
            line_total = product.price * qty

            SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=qty,
                line_total=line_total,
            )

            subtotal += line_total

            # Себестоимость, если есть purchase_price
            if hasattr(product, "purchase_price") and product.purchase_price is not None:
                cost_total += product.purchase_price * qty

            product.stock -= qty
            product.save(update_fields=["stock"])

        # НДС 20% от суммы без НДС
        vat_amount = (subtotal * VAT_RATE).quantize(Decimal("0.01"))
        total = subtotal + vat_amount

        # Чистая прибыль = сумма без НДС - себестоимость
        profit = subtotal - cost_total

        sale.subtotal = subtotal
        sale.vat_amount = vat_amount
        sale.total = total
        sale.profit = profit
        sale.save()

        messages.success(
            request,
            f"Чек успешно пробит. Сумма: {total} ₽ "
            f"(в т.ч. НДС 20%: {vat_amount} ₽, прибыль: {profit} ₽)."
        )
        return redirect("reports:report_daily")

    return render(request, "sales/checkout.html", {"products": products})