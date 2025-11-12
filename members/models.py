# members/models.py

from django.db import models
from accounts.models import Gym

# --- MODELO DE MIEMBROS (EXISTENTE) ---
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


# --- MODELO DE ASISTENCIA (EL QUE FALTABA) ---
class Attendance(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="attendances")
    check_in_time = models.DateTimeField("Hora de Entrada", auto_now_add=True)
    check_out_time = models.DateTimeField("Hora de Salida", null=True, blank=True)

    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        ordering = ['-check_in_time'] # Ordenar por defecto de más reciente a más antiguo

    def __str__(self):
        return f"Asistencia de {self.member.name} el {self.check_in_time.strftime('%Y-%m-%d')}"