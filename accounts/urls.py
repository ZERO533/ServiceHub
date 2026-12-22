from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "accounts"
urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("provider-profile/", views.provider_profile, name="provider_profile"),
    path("profile/", views.role_profile, name="role_profile"),
    path("verification/", views.submit_verification, name="submit_verification"),
    path("face-verification/", views.submit_face_verification, name="submit_face_verification"),
    path("working-hours/", views.working_hours, name="working_hours"),
    path("verification/<int:pk>/private-file/", views.private_document, name="private_document"),
    path(
        "face-verification/<int:pk>/<str:file_type>/private-file/",
        views.private_face_file,
        name="private_face_file",
    ),
]
