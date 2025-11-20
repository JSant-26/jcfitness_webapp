# members/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import date, timedelta, datetime, time
from decimal import Decimal
from .models import Member, Attendance, Payment, PaymentType
from .forms import MemberForm, PaymentForm, PaymentUpdateForm, PaymentTypeForm
from finances.models import Expense, TrainerPayment

class MemberOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        if hasattr(obj, 'gym'):
            return self.request.user.profile.gym == obj.gym
        if hasattr(obj, 'member'):
            return self.request.user.profile.gym == obj.member.gym
        return False

@login_required
def dashboard_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        context = {'ganancias_hoy': 0, 'miembros_presentes': 0, 'membresias_activas': 0, 'por_vencer': 0}
        return render(request, 'members/dashboard.html', context)
    now = datetime.now()
    today = date.today()
    total_earnings_today = Payment.objects.filter(member__gym=current_gym, payment_date__date=today).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    manual_expenses_today = Expense.objects.filter(gym=current_gym, expense_date=today).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    trainer_payments_today = TrainerPayment.objects.filter(trainer__gym=current_gym, payment_date=today).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_expenses_today = manual_expenses_today + trainer_payments_today
    net_earnings_today = total_earnings_today - total_expenses_today
    miembros_presentes_count = Attendance.objects.filter(member__gym=current_gym, check_in_time__lte=now, check_out_time__gte=now).count()
    all_memberships = _calculate_memberships(current_gym)
    active_memberships_count = 0
    expiring_soon_count = 0
    for membership in all_memberships:
        if membership['days_left'] >= 0:
            active_memberships_count += 1
            if membership['days_left'] <= 7:
                expiring_soon_count += 1
    context = {
        'ganancias_hoy': net_earnings_today, 'miembros_presentes': miembros_presentes_count,
        'membresias_activas': active_memberships_count, 'por_vencer': expiring_soon_count,
    }
    return render(request, 'members/dashboard.html', context)

# ... (El resto de vistas NO cambian hasta el final)
@login_required
def member_list_view(request):
    search_query = request.GET.get('q', '')
    try:
        current_gym = request.user.profile.gym
        members_for_this_gym = Member.objects.filter(gym=current_gym)
        if search_query:
            members_for_this_gym = members_for_this_gym.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
        members_for_this_gym = members_for_this_gym.order_by('name')
    except (AttributeError, TypeError):
        members_for_this_gym = Member.objects.all()
        if search_query:
            members_for_this_gym = members_for_this_gym.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
        members_for_this_gym = members_for_this_gym.order_by('name')
    context = {'members': members_for_this_gym, 'search_query': search_query}
    return render(request, 'members/member_list.html', context)

@login_required
def member_add_view(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            new_member = form.save(commit=False)
            new_member.gym = request.user.profile.gym
            new_member.save()
            return redirect('member-list')
    else:
        form = MemberForm()
    context = {'form': form, 'title': 'Añadir Nuevo Miembro'}
    return render(request, 'members/member_form.html', context)

class MemberUpdateView(LoginRequiredMixin, MemberOwnerMixin, UpdateView):
    model = Member
    form_class = MemberForm
    template_name = 'members/member_form.html'
    success_url = reverse_lazy('member-list')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Miembro'
        return context

class MemberDeleteView(LoginRequiredMixin, MemberOwnerMixin, DeleteView):
    model = Member
    template_name = 'members/member_confirm_delete.html'
    success_url = reverse_lazy('member-list')

# --- VISTA DE ASISTENCIAS CON LA LÓGICA CORREGIDA ---
@login_required
def attendance_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    
    now = datetime.now()
    
    # --- Lógica de Acciones (POST) ---
    if request.method == 'POST':
        if 'check_in_member_id' in request.POST:
            member_id = request.POST.get('check_in_member_id')
            member = Member.objects.get(pk=member_id, gym=current_gym)
            if not Attendance.objects.filter(member=member, check_in_time__lte=now, check_out_time__gte=now).exists():
                check_in_time = now
                auto_check_out_time = check_in_time + timedelta(hours=2)
                Attendance.objects.create(member=member, check_in_time=check_in_time, check_out_time=auto_check_out_time, is_manual_checkout=False)
        
        elif 'check_out_attendance_id' in request.POST:
            attendance_id = request.POST.get('check_out_attendance_id')
            # Buscamos la sesión activa para cerrarla
            attendance = Attendance.objects.get(pk=attendance_id, member__gym=current_gym, check_in_time__lte=now, check_out_time__gte=now)
            attendance.check_out_time = now
            attendance.is_manual_checkout = True
            attendance.save()
            
        return redirect('attendance')

    # --- Lógica de Visualización (GET) ---
    search_query = request.GET.get('q', '')
    members = Member.objects.filter(gym=current_gym)
    if search_query:
        members = members.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
    members = members.order_by('name')

    active_sessions = Attendance.objects.filter(member__gym=current_gym, check_in_time__lte=now, check_out_time__gte=now)
    active_sessions_dict = {session.member_id: session.id for session in active_sessions}
    
    members_with_status = []
    for member in members:
        is_checked_in = member.id in active_sessions_dict
        attendance_id = active_sessions_dict.get(member.id)
        members_with_status.append({'member': member, 'is_checked_in': is_checked_in, 'attendance_id': attendance_id})
        
    context = {'members_with_status': members_with_status, 'search_query': search_query}
    return render(request, 'members/attendance.html', context)

@login_required
def attendance_history_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    selected_date_str = request.GET.get('date', date.today().isoformat())
    selected_date = date.fromisoformat(selected_date_str)
    attendances = Attendance.objects.filter(member__gym=current_gym, check_in_time__date=selected_date).order_by('check_in_time')
    context = {'attendances': attendances, 'selected_date': selected_date}
    return render(request, 'members/attendance_history.html', context)

def _calculate_memberships(gym):
    today = date.today()
    all_members = Member.objects.filter(gym=gym)
    all_memberships = []
    for member in all_members:
        payments = member.payments.filter(payment_type__duration_days__gte=1).order_by('payment_date')
        if not payments.exists(): continue
        last_payment = None
        expiration_date = None
        for payment in payments:
            days_to_add = payment.payment_type.duration_days
            payment_date = payment.payment_date.date()
            if expiration_date and payment_date <= expiration_date:
                expiration_date += timedelta(days=days_to_add)
            else:
                expiration_date = payment_date + timedelta(days=days_to_add)
            last_payment = payment
        if expiration_date:
            days_left = (expiration_date - today).days
            all_memberships.append({
                'member': member, 'last_payment_type': last_payment.payment_type.name,
                'last_payment_date': last_payment.payment_date, 'expiration_date': expiration_date,
                'days_left': days_left,
            })
    return all_memberships

@login_required
def membership_active_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError): return redirect('dashboard')
    all_memberships = _calculate_memberships(current_gym)
    active_memberships = sorted([m for m in all_memberships if m['days_left'] >= 0], key=lambda x: x['days_left'])
    context = {'active_memberships': active_memberships}
    return render(request, 'members/memberships_active.html', context)

@login_required
def membership_expired_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError): return redirect('dashboard')
    all_memberships = _calculate_memberships(current_gym)
    expired_memberships = sorted([m for m in all_memberships if m['days_left'] < 0], key=lambda x: x['expiration_date'], reverse=True)
    context = {'expired_memberships': expired_memberships}
    return render(request, 'members/memberships_expired.html', context)

@login_required
def payment_history_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError): return redirect('dashboard')
    recent_payments = Payment.objects.filter(member__gym=current_gym).order_by('-payment_date')[:50]
    context = {'recent_payments': recent_payments}
    return render(request, 'members/payment_history.html', context)

@login_required
def payment_view(request, member_id=None):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    
    if request.method == 'POST' and member_id:
        member = get_object_or_404(Member, pk=member_id, gym=current_gym)
        form = PaymentForm(request.POST, gym=current_gym)
        if form.is_valid():
            payment_type = form.cleaned_data['payment_type']
            payment_date_obj = form.cleaned_data['payment_date']
            
            now = datetime.now()
            if payment_date_obj == date.today():
                payment_datetime = now
            else:
                payment_datetime = datetime.combine(payment_date_obj, time(12, 0))

            Payment.objects.create(
                member=member,
                payment_type=payment_type,
                amount=payment_type.price,
                payment_date=payment_datetime
            )
            
            # --- ¡LÓGICA CORREGIDA Y ROBUSTA! ---
            # Comprobamos por la duración en días, no por el nombre.
            if payment_type.duration_days == 1 and payment_date_obj == date.today():
                # Evitar doble check-in si ya tiene una sesión activa
                if not Attendance.objects.filter(member=member, check_in_time__lte=now, check_out_time__gte=now).exists():
                    auto_check_out_time = now + timedelta(hours=2)
                    Attendance.objects.create(member=member, check_in_time=now, check_out_time=auto_check_out_time, is_manual_checkout=False)
        return redirect('payments')

    search_query = request.GET.get('q', '')
    members = Member.objects.filter(gym=current_gym).order_by('name')
    if search_query:
        members = members.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
    
    payment_form = PaymentForm(gym=current_gym)
    context = {'members': members, 'search_query': search_query, 'payment_form': payment_form}
    return render(request, 'members/payments.html', context)

class PaymentUpdateView(LoginRequiredMixin, MemberOwnerMixin, UpdateView):
    model = Payment
    form_class = PaymentUpdateForm
    template_name = 'members/payment_form.html'
    success_url = reverse_lazy('memberships-history')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['gym'] = self.request.user.profile.gym
        return kwargs

    def form_valid(self, form):
        # Cuando el formulario es válido, actualizamos el pago
        payment = form.save(commit=False)
        payment.amount = payment.payment_type.price
        
        # Reconstruimos el payment_date con la nueva fecha y la hora original
        new_date = form.cleaned_data['payment_date_only']
        original_time = self.object.payment_date.time()
        payment.payment_date = datetime.combine(new_date, original_time)
        
        payment.save()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f"Editar Pago de {self.object.member.name}"
        return context

class PaymentDeleteView(LoginRequiredMixin, MemberOwnerMixin, DeleteView):
    model = Payment
    template_name = 'members/payment_confirm_delete.html'
    success_url = reverse_lazy('memberships-history')

@login_required
def payment_type_list_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    if request.method == 'POST':
        form = PaymentTypeForm(request.POST)
        if form.is_valid():
            new_payment_type = form.save(commit=False)
            new_payment_type.gym = current_gym
            new_payment_type.save()
            return redirect('payment-type-list')
    else:
        form = PaymentTypeForm()
    payment_types = PaymentType.objects.filter(gym=current_gym)
    context = {'form': form, 'payment_types': payment_types}
    return render(request, 'members/payment_type_list.html', context)

class PaymentTypeUpdateView(LoginRequiredMixin, MemberOwnerMixin, UpdateView):
    model = PaymentType
    form_class = PaymentTypeForm
    template_name = 'members/payment_type_form.html'
    success_url = reverse_lazy('payment-type-list')

class PaymentTypeDeleteView(LoginRequiredMixin, MemberOwnerMixin, DeleteView):
    model = PaymentType
    template_name = 'members/payment_type_confirm_delete.html'
    success_url = reverse_lazy('payment-type-list')

# --- ¡NUEVA VISTA PARA CONFIGURACIÓN! ---
@login_required
def settings_view(request):
    # Por ahora, solo renderiza la plantilla. La lógica la añadiremos con JS.
    return render(request, 'members/settings.html')