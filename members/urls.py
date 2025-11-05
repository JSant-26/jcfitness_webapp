# members/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.member_list_view, name='member-list'),
    path('add/', views.member_add_view, name='member-add'),
    # Django necesita saber que el ID del miembro vendrá en la URL.
    path('<int:pk>/update/', views.MemberUpdateView.as_view(), name='member-update'),
    path('<int:pk>/delete/', views.MemberDeleteView.as_view(), name='member-delete'),
]