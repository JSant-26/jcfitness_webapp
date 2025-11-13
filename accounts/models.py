# accounts/models.py

from django.db import models
from django.contrib.auth.models import User
# LA LÍNEA PROBLEMÁTICA HA SIDO ELIMINADA

class Gym(models.Model):
    name = models.CharField(max_length=200, unique=True, help_text="El nombre único del gimnasio.")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_gym")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="profiles")
    def __str__(self): return f"Perfil de {self.user.username} en {self.gym.name}"