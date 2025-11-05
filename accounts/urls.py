# accounts/urls.py

from django.urls import path
from django.contrib.auth import views as auth_views

urlpatterns = [
    # La URL para /accounts/login/
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    # La URL para /accounts/logout/
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]