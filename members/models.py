# members/models.py

from django.db import models
from accounts.models import Gym
from django.utils import timezone # ¡Añadimos timezone!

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

class Attendance(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="attendances")
    check_in_time = models.DateTimeField("Hora de Entrada")
    check_out_time = models.DateTimeField("Hora de Salida")
    is_manual_checkout = models.BooleanField("Salida Manual", default=False)
    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        ordering = ['-check_in_time']
    def __str__(self):
        return f"Asistencia de {self.member.name} el {self.check_in_time.strftime('%Y-%m-%d')}"

class PaymentType(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="payment_types")
    name = models.CharField("Nombre del Plan", max_length=50)
    price = models.DecimalField("Precio", max_digits=10, decimal_places=2)
    duration_days = models.IntegerField("Duración en Días", default=0)
    class Meta:
        verbose_name = "Tipo de Pago"
        verbose_name_plural = "Tipos de Pago"
        unique_together = ('gym', 'name')
    def __str__(self):
        return f"{self.name} (${self.price:,.0f})"

# --- MODELO DE PAGOS ACTUALIZADO ---
class Payment(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="payments")
    # Almacenamos el tipo de pago, pero si se borra, no borramos el pago.
    payment_type = models.ForeignKey(PaymentType, on_delete=models.SET_NULL, null=True)
    # Guardamos el monto al momento del pago para mantener la integridad histórica
    amount = models.DecimalField("Monto Pagado", max_digits=10, decimal_places=2)
    
    # --- ¡LA CORRECCIÓN ESTÁ AQUÍ! ---
    # Quitamos auto_now_add y ponemos un default.
    # Ahora nuestro código tiene el control total sobre este campo.
    payment_date = models.DateTimeField("Fecha de Pago", default=timezone.now)

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ['-payment_date']

    def __str__(self):
        return f"Pago de {self.amount} para {self.member.name}"