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
    # ¡NUEVAS RUTAS!
    path('payments/', views.payment_view, name='payments'),
    path('memberships/', views.membership_view, name='memberships'),
]