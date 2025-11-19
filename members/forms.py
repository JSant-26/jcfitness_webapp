# members/forms.py

from django import forms
from .models import Member, Payment, PaymentType # ¡Añadimos Payment!
from datetime import date

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        # ¡No incluimos 'gym'! Se asignará automáticamente para evitar errores.
        fields = ['name', 'lastname', 'phone', 'email', 'gender']
        labels = {
            'name': 'Nombre', 'lastname': 'Apellido', 'phone': 'Teléfono',
            'email': 'Correo Electrónico', 'gender': 'Sexo',
        }

# Este es el formulario para la MODAL de creación de pagos
class PaymentForm(forms.Form):
    payment_type = forms.ModelChoiceField(
        queryset=PaymentType.objects.none(), 
        label="Tipo de Pago",
        required=True
    )
    payment_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'), 
        label="Fecha de Pago",
        initial=date.today 
    )

    def __init__(self, *args, **kwargs):
        gym = kwargs.pop('gym', None)
        super().__init__(*args, **kwargs)
        if gym:
            self.fields['payment_type'].empty_label = "--------- "
            self.fields['payment_type'].queryset = PaymentType.objects.filter(gym=gym)

# --- ¡NUEVO FORMULARIO PARA LA PÁGINA DE EDICIÓN! ---
class PaymentUpdateForm(forms.ModelForm):
    payment_date_only = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        label="Fecha de Pago"
    )

    class Meta:
        model = Payment
        fields = ['payment_type', 'payment_date_only']
        labels = {'payment_type': 'Tipo de Pago'}

    def __init__(self, *args, **kwargs):
        gym = kwargs.pop('gym', None)
        super().__init__(*args, **kwargs)
        
        # Si estamos editando (hay una 'instance'), extraemos la fecha
        if self.instance and self.instance.pk:
            self.fields['payment_date_only'].initial = self.instance.payment_date.date()

        if gym:
            self.fields['payment_type'].queryset = PaymentType.objects.filter(gym=gym)

# --- ¡NUEVO FORMULARIO PARA GESTIONAR TIPOS DE PAGO! ---
class PaymentTypeForm(forms.ModelForm):
    class Meta:
        model = PaymentType
        fields = ['name', 'price', 'duration_days']
        labels = {
            'name': 'Nombre del Plan',
            'price': 'Precio',
            'duration_days': 'Duración (en días)',
        }