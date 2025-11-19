# finances/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # Rutas de Entrenadores
    path('trainers/', views.trainer_list_view, name='trainer-list'),
    path('trainers/payments/', views.trainer_payment_view, name='trainer-payment'),
    
    path('trainers/<int:pk>/update/', views.TrainerUpdateView.as_view(), name='trainer-update'),
    path('trainers/<int:pk>/delete/', views.TrainerDeleteView.as_view(), name='trainer-delete'),

    # Rutas para Tipos de Gastos
    path('expenses/types/', views.expense_type_list_view, name='expense-type-list'),
    
    # --- ¡LA CORRECCIÓN ESTÁ AQUÍ! ---
    # Cambiamos 'as_s_view' por 'as_view'
    path('expenses/types/<int:pk>/update/', views.ExpenseTypeUpdateView.as_view(), name='expense-type-update'),
    
    path('expenses/types/<int:pk>/delete/', views.ExpenseTypeDeleteView.as_view(), name='expense-type-delete'),

    # Ruta de Gastos
    path('expenses/', views.expense_list_view, name='expense-list'),

    # ¡NUEVAS RUTAS PARA EDITAR Y ELIMINAR GASTOS!
    path('expenses/<int:pk>/update/', views.ExpenseUpdateView.as_view(), name='expense-update'),
    path('expenses/<int:pk>/delete/', views.ExpenseDeleteView.as_view(), name='expense-delete'),

    # Rutas de Ganancias
    path('earnings/daily/', views.daily_earnings_view, name='daily-earnings'),
    path('earnings/monthly/', views.monthly_earnings_view, name='monthly-earnings'),
]