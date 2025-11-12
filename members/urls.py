# members/urls.py

from django.urls import path
from . import views # Importamos todas las vistas del archivo views.py

urlpatterns = [
    # Rutas existentes
    path('', views.member_list_view, name='member-list'),
    path('add/', views.member_add_view, name='member-add'),
    path('<int:pk>/update/', views.MemberUpdateView.as_view(), name='member-update'),
    path('<int:pk>/delete/', views.MemberDeleteView.as_view(), name='member-delete'),
    
    # --- RUTA QUE FALTABA ---
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Ruta existente de asistencias
    path('attendance/', views.attendance_view, name='attendance'),
]