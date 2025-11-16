# reports/views.py
from datetime import date

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render

from sales.models import Sale


@login_required
def report_daily(request):
    today = date.today()

    sales_qs = (
        Sale.objects
        .filter(created_at__date=today)
        .prefetch_related("items__product")
        .order_by("-id")
    )

    summary = sales_qs.aggregate(
        total_quantity=Sum("items__quantity"),
        total_revenue=Sum("total"),        # сумма с НДС
        total_vat=Sum("vat_amount"),       # суммарный НДС
        total_profit=Sum("profit"),        # суммарная прибыль
    )

    context = {
        "date": today,
        "sales": sales_qs,
        "total_quantity": summary["total_quantity"] or 0,
        "total_revenue": summary["total_revenue"] or 0,
        "total_vat": summary["total_vat"] or 0,
        "total_profit": summary["total_profit"] or 0,
    }
    return render(request, "reports/report_daily.html", context)