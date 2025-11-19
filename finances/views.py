# finances/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from datetime import date, datetime
from decimal import Decimal
from .models import Trainer, TrainerPayment, ExpenseType, Expense
from .forms import TrainerForm, TrainerPaymentForm, ExpenseTypeForm, ExpenseForm
from members.models import Payment
from finances.models import Expense, TrainerPayment, DailySummary

class TrainerOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        if hasattr(obj, 'gym'):
            return self.request.user.profile.gym == obj.gym
        elif hasattr(obj, 'member'):
             return self.request.user.profile.gym == obj.member.gym
        return False

# --- VISTA PARA LA SUB-PESTAÑA "GESTIONAR ENTRENADORES" ---
@login_required
def trainer_list_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    if request.method == 'POST':
        form = TrainerForm(request.POST)
        if form.is_valid():
            new_trainer = form.save(commit=False)
            new_trainer.gym = current_gym
            new_trainer.save()
            return redirect('trainer-list')
    else:
        form = TrainerForm()
    trainers = Trainer.objects.filter(gym=current_gym)
    context = {'form': form, 'trainers': trainers}
    return render(request, 'finances/trainer_list.html', context)

class TrainerUpdateView(LoginRequiredMixin, TrainerOwnerMixin, UpdateView):
    model = Trainer
    form_class = TrainerForm
    template_name = 'finances/trainer_form.html'
    success_url = reverse_lazy('trainer-list')

class TrainerDeleteView(LoginRequiredMixin, TrainerOwnerMixin, DeleteView):
    model = Trainer
    template_name = 'finances/trainer_confirm_delete.html'
    success_url = reverse_lazy('trainer-list')

# --- VISTA DE PAGO A ENTRENADORES ACTUALIZADA ---
@login_required
def trainer_payment_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')

    if request.method == 'POST':
        payment_form = TrainerPaymentForm(request.POST, gym=current_gym)
        if payment_form.is_valid():
            # No guardamos directamente para poder modificar la fecha
            new_payment = payment_form.save(commit=False)
            
            # ¡LA CORRECCIÓN ESTÁ AQUÍ!
            # La fecha viene directamente del formulario y se asigna.
            # No se usa datetime.now()
            new_payment.payment_date = payment_form.cleaned_data['payment_date']
            
            new_payment.save()
            return redirect('trainer-payment')
    else:
        payment_form = TrainerPaymentForm(gym=current_gym)
    
    recent_payments = TrainerPayment.objects.filter(trainer__gym=current_gym).order_by('-payment_date')[:25]
    context = {
        'payment_form': payment_form,
        'recent_payments': recent_payments,
    }
    return render(request, 'finances/trainer_payments.html', context)


@login_required
def expense_type_list_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    if request.method == 'POST':
        form = ExpenseTypeForm(request.POST)
        if form.is_valid():
            new_expense_type = form.save(commit=False)
            new_expense_type.gym = current_gym
            new_expense_type.save()
            return redirect('expense-type-list')
    else:
        form = ExpenseTypeForm()
    expense_types = ExpenseType.objects.filter(gym=current_gym)
    context = {'form': form, 'expense_types': expense_types}
    return render(request, 'finances/expense_type_list.html', context)

class ExpenseTypeUpdateView(LoginRequiredMixin, TrainerOwnerMixin, UpdateView):
    model = ExpenseType
    form_class = ExpenseTypeForm
    template_name = 'finances/expense_type_form.html'
    success_url = reverse_lazy('expense-type-list')

class ExpenseTypeDeleteView(LoginRequiredMixin, TrainerOwnerMixin, DeleteView):
    model = ExpenseType
    template_name = 'finances/expense_type_confirm_delete.html'
    success_url = reverse_lazy('expense-type-list')

@login_required
def expense_list_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    selected_date_str = request.GET.get('date', date.today().isoformat())
    selected_date = date.fromisoformat(selected_date_str)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, gym=current_gym)
        if form.is_valid():
            new_expense = form.save(commit=False)
            new_expense.gym = current_gym
            new_expense.save()
            return redirect(f"{reverse_lazy('expense-list')}?date={selected_date_str}")
    else:
        form = ExpenseForm(gym=current_gym, initial={'expense_date': selected_date})
    manual_expenses = Expense.objects.filter(gym=current_gym, expense_date=selected_date)
    trainer_payment_total = TrainerPayment.objects.filter(
        trainer__gym=current_gym, payment_date=selected_date
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    manual_expenses_total = manual_expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    grand_total = manual_expenses_total + trainer_payment_total
    context = {
        'form': form, 'selected_date': selected_date, 'manual_expenses': manual_expenses,
        'trainer_payment_total': trainer_payment_total, 'grand_total': grand_total,
    }
    return render(request, 'finances/expense_list.html', context)

# --- ¡NUEVAS VISTAS PARA EDITAR Y ELIMINAR GASTOS! ---
class ExpenseUpdateView(LoginRequiredMixin, TrainerOwnerMixin, UpdateView):
    model = Expense
    form_class = ExpenseForm
    template_name = 'finances/expense_form.html'
    
    def get_success_url(self):
        # Redirigir de vuelta al día del gasto que se editó
        expense_date = self.object.expense_date.isoformat()
        return f"{reverse_lazy('expense-list')}?date={expense_date}"

    def get_form_kwargs(self):
        # Pasamos el 'gym' al constructor del formulario
        kwargs = super().get_form_kwargs()
        kwargs['gym'] = self.request.user.profile.gym
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Editar Gasto"
        return context

class ExpenseDeleteView(LoginRequiredMixin, TrainerOwnerMixin, DeleteView):
    model = Expense
    template_name = 'finances/expense_confirm_delete.html'
    
    def get_success_url(self):
        # Redirigir de vuelta al día del gasto que se eliminó
        expense_date = self.object.expense_date.isoformat()
        return f"{reverse_lazy('expense-list')}?date={expense_date}"

@login_required
def daily_earnings_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    selected_date_str = request.GET.get('date', date.today().isoformat())
    selected_date = date.fromisoformat(selected_date_str)
    daily_payments = Payment.objects.filter(member__gym=current_gym, payment_date__date=selected_date)
    total_earnings = daily_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    manual_expenses_total = Expense.objects.filter(gym=current_gym, expense_date=selected_date).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    trainer_payment_total = TrainerPayment.objects.filter(trainer__gym=current_gym, payment_date=selected_date).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_expenses = manual_expenses_total + trainer_payment_total
    net_earnings = total_earnings - total_expenses
    context = {
        'selected_date': selected_date, 'daily_payments': daily_payments.order_by('-payment_date'),
        'total_earnings': total_earnings, 'total_expenses': total_expenses,
        'net_earnings': net_earnings,
    }
    return render(request, 'finances/daily_earnings.html', context)

@login_required
def monthly_earnings_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    earnings_data = Payment.objects.filter(
        member__gym=current_gym
    ).annotate(
        month=TruncMonth('payment_date')
    ).values(
        'month'
    ).annotate(
        total_earnings=Sum('amount')
    ).order_by('-month')
    manual_expenses_data = Expense.objects.filter(
        gym=current_gym
    ).annotate(
        month=TruncMonth('expense_date')
    ).values('month').annotate(total=Sum('amount')).order_by('-month')
    trainer_payments_data = TrainerPayment.objects.filter(
        trainer__gym=current_gym
    ).annotate(
        month=TruncMonth('payment_date')
    ).values('month').annotate(total=Sum('amount')).order_by('-month')
    manual_expenses_dict = {item['month'].strftime('%Y-%m'): item['total'] for item in manual_expenses_data}
    trainer_payments_dict = {item['month'].strftime('%Y-%m'): item['total'] for item in trainer_payments_data}
    summary = []
    for earning in earnings_data:
        month_key = earning['month'].strftime('%Y-%m')
        manual_expense = manual_expenses_dict.get(month_key, Decimal('0.00'))
        trainer_payment = trainer_payments_dict.get(month_key, Decimal('0.00'))
        total_expenses = manual_expense + trainer_payment
        net_earning = earning['total_earnings'] - total_expenses
        summary.append({
            'month': earning['month'],
            'total_earnings': earning['total_earnings'],
            'total_expenses': total_expenses,
            'net_earning': net_earning,
        })
    context = { 'summary': summary }
    return render(request, 'finances/monthly_earnings.html', context)