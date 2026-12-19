from django.urls import path
import views

urlpatterns = [
    path("v1/csrf", views.csrf),
    path("v1/register", views.register),
    path("v1/login", views.sign_in),
    path("v1/session", views.session),
    path("v1/logout", views.sign_out),
]
