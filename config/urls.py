# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Redirige la raíz del sitio directamente al login
    path('', RedirectView.as_view(url='/accounts/login/', permanent=True)),
    
    path('admin/', admin.site.urls),
    # Le dice a Django: si la URL empieza con 'accounts/',
    # busca el resto de la ruta en el archivo accounts/urls.py
    path('accounts/', include('accounts.urls')),
    
    # Hemos agrupado todas las URLs de la app 'members' bajo una misma ruta
    path('members/', include('members.urls')),
    
    # --- ¡LA LÍNEA QUE FALTABA! ---
    # Le dice a Django que cualquier URL que empiece con 'finances/'
    # debe ser manejada por el archivo de rutas de la app 'finances'.
    path('finances/', include('finances.urls')),
]

# Esta parte para servir archivos estáticos en desarrollo no cambia
if settings.DEBUG:
    # Nota: He corregido un pequeño error aquí, debe ser STATIC_URL y STATIC_ROOT
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)