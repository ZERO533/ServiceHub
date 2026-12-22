from django.urls import path
from . import views

app_name = "marketplace"
urlpatterns = [
    path("", views.home, name="home"),
    path("services/<int:pk>/", views.service_detail, name="service_detail"),
    path("provider/services/", views.provider_services, name="provider_services"),
    path("provider/services/new/", views.service_create, name="service_create"),
    path("provider/services/<int:pk>/edit/", views.service_edit, name="service_edit"),
]
