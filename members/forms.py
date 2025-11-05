# members/forms.py

from django import forms
from .models import Member

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        # ¡No incluimos 'gym'! Se asignará automáticamente para evitar errores.
        fields = ['name', 'lastname', 'phone', 'email', 'gender']