# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings # ¡Nueva importación!
from django.conf.urls.static import static # ¡Nueva importación!

urlpatterns = [
    # Redirige la raíz del sitio directamente al login
    path('', RedirectView.as_view(url='/accounts/login/', permanent=True)),
    
    path('admin/', admin.site.urls),
    # Le dice a Django: si la URL empieza con 'accounts/',
    # busca el resto de la ruta en el archivo accounts/urls.py
    path('accounts/', include('accounts.urls')),
    
    # Hemos agrupado todas las URLs de la app 'members' bajo una misma ruta
    path('members/', include('members.urls')),
]

# --- ¡LA LÍNEA MÁGICA QUE ARREGLA EL PROBLEMA! ---
# Esto solo se ejecuta cuando DEBUG es True (en desarrollo)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)