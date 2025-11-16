from django.urls import path
from . import views

app_name = "products"

urlpatterns = [
    # Список товаров: /products/
    path("", views.product_list, name="list"),

    # ----- API-эндпоинты (они у тебя уже есть в views.py) -----
    path("api/<int:pk>/", views.product_detail_api, name="product_detail_api"),
    path("api/<int:pk>/update/", views.product_update_api, name="product_update_api"),
    path("api/<int:pk>/image/delete/", views.product_image_delete_api, name="product_image_delete_api"),
    path("api/create/", views.product_create_api, name="product_create_api"),
]