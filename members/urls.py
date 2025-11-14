# members/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Rutas de Miembros
    path('', views.member_list_view, name='member-list'),
    path('add/', views.member_add_view, name='member-add'),
    path('<int:pk>/update/', views.MemberUpdateView.as_view(), name='member-update'),
    path('<int:pk>/delete/', views.MemberDeleteView.as_view(), name='member-delete'),
    
    # Rutas de Asistencia
    path('attendance/', views.attendance_view, name='attendance'),
    path('attendance/history/', views.attendance_history_view, name='attendance-history'),
    
    # Ruta de Pagos
    path('payments/', views.payment_view, name='payments'),
    
    # --- ¡RUTAS DE MEMBRESÍAS CORREGIDAS! ---
    path('memberships/', views.membership_active_view, name='memberships-active'), 
    path('memberships/expired/', views.membership_expired_view, name='memberships-expired'),
    path('memberships/history/', views.payment_history_view, name='memberships-history'),
]