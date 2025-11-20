# reports/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.attendance_reports_view, name='reports-attendance'),
    path('finances/', views.finance_reports_view, name='reports-finances'),
    path('expenses/', views.expense_reports_view, name='reports-expenses'),
    path('memberships/', views.membership_reports_view, name='reports-memberships'),
]