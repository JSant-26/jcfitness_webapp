# finances/forms.py

from django import forms
from .models import Trainer, TrainerPayment, ExpenseType, Expense
from datetime import date # ¡Asegúrate de que 'date' está importado!

class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = ['name', 'lastname']
        labels = {'name': 'Nombre', 'lastname': 'Apellido'}

class TrainerPaymentForm(forms.ModelForm):
    class Meta:
        model = TrainerPayment
        fields = ['trainer', 'amount', 'payment_date']
        labels = {
            'trainer': 'Entrenador',
            'amount': 'Monto a Pagar',
            'payment_date': 'Fecha de Pago',
        }
        widgets = {
            # El widget ya está correctamente definido como un input de fecha
            'payment_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        gym = kwargs.pop('gym', None)
        super().__init__(*args, **kwargs)
        
        # --- ¡LA CORRECCIÓN ESTÁ AQUÍ! ---
        # Establecemos el valor inicial del campo de fecha.
        self.fields['payment_date'].initial = date.today()
        
        if gym:
            # Esta lógica para filtrar los entrenadores del gimnasio sigue siendo correcta.
            self.fields['trainer'].queryset = Trainer.objects.filter(gym=gym)

class ExpenseTypeForm(forms.ModelForm):
    class Meta:
        model = ExpenseType
        fields = ['name']
        labels = {'name': 'Nombre del Tipo de Gasto'}

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['expense_type', 'amount', 'expense_date']
        labels = {
            'expense_type': 'Tipo de Gasto',
            'amount': 'Monto',
            'expense_date': 'Fecha del Gasto',
        }
        widgets = {
            'expense_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        gym = kwargs.pop('gym', None)
        super().__init__(*args, **kwargs)
        self.fields['expense_date'].initial = date.today()
        if gym:
            self.fields['expense_type'].queryset = ExpenseType.objects.filter(gym=gym)