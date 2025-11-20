# accounts/views.py

from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages

def logout_view(request):
    """
    Cierra la sesión del usuario, añade un mensaje de éxito y lo redirige 
    directamente a la URL con el nombre 'login'.
    """
    logout(request)
    messages.success(request, "Has cerrado sesión con éxito.")
    return redirect('login')