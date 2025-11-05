# accounts/admin.py

from django.contrib import admin
from .models import Gym, Profile

admin.site.register(Gym)
admin.site.register(Profile)