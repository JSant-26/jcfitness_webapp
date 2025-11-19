# reports/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.attendance_reports_view, name='reports-attendance'),
    # ¡NUEVA RUTA!
    path('finances/', views.finance_reports_view, name='reports-finances'),
]