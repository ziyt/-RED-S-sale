# reports/urls.py
from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    # Отчёт за день
    path("daily/", views.report_daily, name="report_daily"),
]