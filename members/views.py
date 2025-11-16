# members/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.utils import timezone
from datetime import date, timedelta, datetime
from decimal import Decimal
from .models import Member, Attendance, Payment, PaymentType
from .forms import MemberForm, PaymentForm, PaymentUpdateForm # ¡Añadimos el nuevo form!

class MemberOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        if isinstance(obj, Member): return self.request.user.profile.gym == obj.gym
        if isinstance(obj, Payment): return self.request.user.profile.gym == obj.member.gym
        return False

@login_required
def dashboard_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        context = {'ganancias_hoy': 0, 'miembros_presentes': 0, 'membresias_activas': 0, 'por_vencer': 0}
        return render(request, 'members/dashboard.html', context)
    now = timezone.now()
    miembros_presentes_count = Attendance.objects.filter(member__gym=current_gym, check_in_time__lte=now, check_out_time__gte=now).count()
    context = {'ganancias_hoy': 0, 'miembros_presentes': miembros_presentes_count, 'membresias_activas': 0, 'por_vencer': 0}
    return render(request, 'members/dashboard.html', context)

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

@login_required
def attendance_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    now = timezone.now()
    if request.method == 'POST':
        if 'check_in_member_id' in request.POST:
            member_id = request.POST.get('check_in_member_id')
            member = Member.objects.get(pk=member_id, gym=current_gym)
            if not Attendance.objects.filter(member=member, check_out_time__gte=now).exists():
                check_in_time = now
                auto_check_out_time = check_in_time + timedelta(hours=2)
                Attendance.objects.create(member=member, check_in_time=check_in_time, check_out_time=auto_check_out_time, is_manual_checkout=False)
        elif 'check_out_attendance_id' in request.POST:
            attendance_id = request.POST.get('check_out_attendance_id')
            attendance = Attendance.objects.get(pk=attendance_id, member__gym=current_gym, check_out_time__gte=now)
            attendance.check_out_time = now
            attendance.is_manual_checkout = True
            attendance.save()
        return redirect('attendance')
    search_query = request.GET.get('q', '')
    members = Member.objects.filter(gym=current_gym)
    if search_query:
        members = members.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
    members = members.order_by('name')
    active_sessions = Attendance.objects.filter(member__gym=current_gym, check_out_time__gte=now)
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
    today = timezone.now().date()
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
            payment_datetime = datetime.combine(payment_date_obj, datetime.now().time())
            Payment.objects.create(
                member=member, payment_type=payment_type,
                amount=payment_type.price, payment_date=payment_datetime
            )
        return redirect('payments')
    search_query = request.GET.get('q', '')
    members = Member.objects.filter(gym=current_gym).order_by('name')
    if search_query:
        members = members.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
    payment_form = PaymentForm(gym=current_gym)
    context = {'members': members, 'search_query': search_query, 'payment_form': payment_form}
    return render(request, 'members/payments.html', context)

@login_required
def payment_history_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    recent_payments = Payment.objects.filter(member__gym=current_gym).order_by('-payment_date')[:50]
    context = {'recent_payments': recent_payments}
    return render(request, 'members/payment_history.html', context)

# --- VISTA DE EDICIÓN DE PAGOS ACTUALIZADA ---
class PaymentUpdateView(LoginRequiredMixin, MemberOwnerMixin, UpdateView):
    model = Payment
    form_class = PaymentUpdateForm # ¡Usamos nuestro nuevo ModelForm!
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

# La vista de eliminar no necesita cambios
class PaymentDeleteView(LoginRequiredMixin, MemberOwnerMixin, DeleteView):
    model = Payment
    template_name = 'members/payment_confirm_delete.html'
    success_url = reverse_lazy('memberships-history')