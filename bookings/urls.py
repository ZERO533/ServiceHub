from django.urls import path
from . import views

app_name = "bookings"
urlpatterns = [
    path("new/<int:service_id>/", views.create, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/status/<str:status>/", views.change_status, name="change_status"),
    path("<str:kind>/<int:pk>/complaint/", views.complaint_create, name="complaint_create"),
    path("<str:kind>/<int:pk>/refund/", views.refund_create, name="refund_create"),
]
