# members/admin.py

from django.contrib import admin
from .models import Member

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'lastname', 'phone', 'email', 'gym', 'registration_date')
    list_filter = ('gym',)
    search_fields = ('name', 'lastname', 'email')