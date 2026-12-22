from django.urls import path
from . import views

app_name = "orders"
urlpatterns = [
    path("", views.products, name="products"),
    path("products/new/", views.product_create, name="product_create"),
    path("new/<int:product_id>/", views.create_order, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/confirm/", views.merchant_confirm, name="merchant_confirm"),
    path("delivery/availability/", views.delivery_availability, name="delivery_availability"),
]
