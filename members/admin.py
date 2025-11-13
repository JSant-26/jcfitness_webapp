# members/admin.py

from django.contrib import admin
from .models import Member, Attendance, Payment, PaymentType

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'lastname', 'phone', 'email', 'gym', 'registration_date')
    list_filter = ('gym',)
    search_fields = ('name', 'lastname', 'email')

# Registramos los nuevos modelos para poder administrarlos
admin.site.register(Attendance)
admin.site.register(Payment)
admin.site.register(PaymentType)