# members/models.py

from django.db import models
from accounts.models import Gym

class Member(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="members")
    name = models.CharField("Nombre", max_length=100)
    lastname = models.CharField("Apellido", max_length=100, blank=True, null=True)
    phone = models.CharField("Teléfono", max_length=20, blank=True, null=True)
    email = models.EmailField("Correo Electrónico", max_length=100, blank=True, null=True)
    GENDER_CHOICES = [('M', 'Masculino'), ('F', 'Femenino')]
    gender = models.CharField("Sexo", max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    registration_date = models.DateField("Fecha de Registro", auto_now_add=True)

    class Meta:
        verbose_name = "Miembro"
        verbose_name_plural = "Miembros"
        unique_together = ('gym', 'name', 'lastname')

    def __str__(self): return f"{self.name} {self.lastname or ''}"