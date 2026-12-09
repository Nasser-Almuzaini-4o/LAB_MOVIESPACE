from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("theme/toggle/", views.toggle_theme, name="toggle_theme"),
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/login/", views.EmailLoginView.as_view(), name="login"),
    path("accounts/logout/", views.EmailLogoutView.as_view(), name="logout"),
]
