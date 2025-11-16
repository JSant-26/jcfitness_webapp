# accounts/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Gym
from finances.models import ExpenseType

@receiver(post_save, sender=Gym)
def create_default_expense_types(sender, instance, created, **kwargs):
    """
    Esta función se ejecuta automáticamente CADA VEZ que se guarda un Gym.
    """
    # 'created' es True solo la primera vez que se crea el objeto.
    if created:
        # Creamos los tipos de gasto por defecto para el nuevo gimnasio.
        ExpenseType.objects.create(gym=instance, name="Aseo")
        ExpenseType.objects.create(gym=instance, name="Administración")