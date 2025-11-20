# accounts/urls.py

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views # ¡Importamos nuestras vistas!

urlpatterns = [
    # La URL para /accounts/login/
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    
    # Apuntamos la URL de logout a nuestra función personalizada
    path('logout/', views.logout_view, name='logout'),
]