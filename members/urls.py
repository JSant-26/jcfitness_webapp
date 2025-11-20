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
    
    # Rutas de Pagos a Miembros
    path('payments/', views.payment_view, name='payments'),
    path('payments/<int:member_id>/process/', views.payment_view, name='payment-process'),
    
    # ¡NUEVAS RUTAS PARA EDITAR Y ELIMINAR PAGOS!
    path('payments/<int:pk>/update/', views.PaymentUpdateView.as_view(), name='payment-update'),
    path('payments/<int:pk>/delete/', views.PaymentDeleteView.as_view(), name='payment-delete'),
    
    # Rutas de Membresías
    path('memberships/', views.membership_active_view, name='memberships-active'), 
    path('memberships/expired/', views.membership_expired_view, name='memberships-expired'),
    path('memberships/history/', views.payment_history_view, name='memberships-history'),

    # ¡NUEVAS RUTAS PARA GESTIONAR TIPOS DE PAGO!
    path('payment-types/', views.payment_type_list_view, name='payment-type-list'),
    path('payment-types/<int:pk>/update/', views.PaymentTypeUpdateView.as_view(), name='payment-type-update'),
    path('payment-types/<int:pk>/delete/', views.PaymentTypeDeleteView.as_view(), name='payment-type-delete'),

    # ¡NUEVA RUTA PARA CONFIGURACIÓN!
    path('settings/', views.settings_view, name='settings'),
]