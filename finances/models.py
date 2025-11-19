# finances/models.py

from django.db import models
from accounts.models import Gym

# Modelo para los entrenadores
class Trainer(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="trainers")
    name = models.CharField("Nombre", max_length=100)
    lastname = models.CharField("Apellido", max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Entrenador"
        verbose_name_plural = "Entrenadores"
        unique_together = ('gym', 'name', 'lastname')

    def __str__(self):
        return f"{self.name} {self.lastname or ''}"

# Modelo para los pagos a entrenadores
class TrainerPayment(models.Model):
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField("Monto", max_digits=10, decimal_places=2)
    payment_date = models.DateField("Fecha de Pago")

    class Meta:
        verbose_name = "Pago a Entrenador"
        verbose_name_plural = "Pagos a Entrenadores"
        ordering = ['-payment_date']

    def __str__(self):
        return f"Pago de {self.amount} a {self.trainer}"

# Modelo para los TIPOS de gastos configurables (Aseo, Admin, Luz, etc.)
class ExpenseType(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="expense_types")
    name = models.CharField("Nombre del Gasto", max_length=100)

    class Meta:
        verbose_name = "Tipo de Gasto"
        verbose_name_plural = "Tipos de Gasto"
        unique_together = ('gym', 'name')

    def __str__(self):
        return self.name

# Modelo para registrar un GASTO específico
class Expense(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="expenses")
    expense_type = models.ForeignKey(ExpenseType, on_delete=models.PROTECT, related_name="expenses")
    amount = models.DecimalField("Monto", max_digits=10, decimal_places=2)
    expense_date = models.DateField("Fecha del Gasto")

    class Meta:
        verbose_name = "Gasto"
        verbose_name_plural = "Gastos"
        ordering = ['-expense_date']

    def __str__(self):
        return f"Gasto de {self.expense_type.name}: {self.amount}"

# --- ¡NUEVO MODELO PARA ESTADÍSTICAS DIARIAS! ---
class DailySummary(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="daily_summaries")
    date = models.DateField("Fecha")
    total_earnings = models.DecimalField("Ingresos Totales", max_digits=12, decimal_places=2, default=0)
    total_expenses = models.DecimalField("Gastos Totales", max_digits=12, decimal_places=2, default=0)
    net_earnings = models.DecimalField("Ganancias Netas", max_digits=12, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Resumen Diario"
        verbose_name_plural = "Resúmenes Diarios"
        unique_together = ('gym', 'date') # Solo un resumen por día y por gym
        ordering = ['-date']