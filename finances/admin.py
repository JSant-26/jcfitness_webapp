# finances/admin.py

from django.contrib import admin
from .models import Trainer, TrainerPayment, ExpenseType, Expense

admin.site.register(Trainer)
admin.site.register(TrainerPayment)
admin.site.register(ExpenseType)
admin.site.register(Expense)