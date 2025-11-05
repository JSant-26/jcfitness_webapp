# config/urls.py

from django.contrib import admin
from django.urls import path, include # ¡Asegúrate de que 'include' esté aquí!

urlpatterns = [
    path('admin/', admin.site.urls),
    # Le dice a Django: si la URL empieza con 'accounts/',
    # busca el resto de la ruta en el archivo accounts/urls.py
    path('accounts/', include('accounts.urls')),

    # Si la URL empieza con 'members/',
    # busca el resto de la ruta en el archivo members/urls.py
    path('members/', include('members.urls')),
]