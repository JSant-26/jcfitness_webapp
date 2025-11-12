# members/views.py

from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.utils import timezone
from datetime import date, timedelta
from .models import Member, Attendance
from .forms import MemberForm

class MemberOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        # Esta función de seguridad previene que un usuario edite/borre miembros de otro gimnasio
        member = self.get_object()
        return self.request.user.profile.gym == member.gym

@login_required
def dashboard_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        context = {'ganancias_hoy': 0, 'miembros_presentes': 0, 'membresias_activas': 0, 'por_vencer': 0}
        return render(request, 'members/dashboard.html', context)

    two_hours_ago = timezone.now() - timedelta(hours=2)
    miembros_presentes_count = Attendance.objects.filter(
        member__gym=current_gym,
        check_out_time__isnull=True,
        check_in_time__gte=two_hours_ago
    ).count()
    context = {
        'ganancias_hoy': 0,
        'miembros_presentes': miembros_presentes_count,
        'membresias_activas': 0,
        'por_vencer': 0,
    }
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

# --- VISTA PARA LA SUB-PESTAÑA "REGISTRO EN VIVO" ---
@login_required
def attendance_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    if request.method == 'POST':
        if 'check_in_member_id' in request.POST:
            member_id = request.POST.get('check_in_member_id')
            member = Member.objects.get(pk=member_id, gym=current_gym)
            if not Attendance.objects.filter(member=member, check_out_time__isnull=True).exists():
                Attendance.objects.create(member=member)
        elif 'check_out_attendance_id' in request.POST:
            attendance_id = request.POST.get('check_out_attendance_id')
            attendance = Attendance.objects.get(pk=attendance_id, member__gym=current_gym)
            attendance.check_out_time = timezone.now()
            attendance.save()
        return redirect('attendance')
    search_query = request.GET.get('q', '')
    members = Member.objects.filter(gym=current_gym)
    if search_query:
        members = members.filter(Q(name__icontains=search_query) | Q(lastname__icontains=search_query))
    members = members.order_by('name')
    active_attendance_member_ids = Attendance.objects.filter(member__gym=current_gym, check_out_time__isnull=True).values_list('member_id', flat=True)
    members_with_status = []
    for member in members:
        is_checked_in = member.id in active_attendance_member_ids
        attendance_id = None
        if is_checked_in:
            attendance_id = Attendance.objects.get(member=member, check_out_time__isnull=True).id
        members_with_status.append({'member': member, 'is_checked_in': is_checked_in, 'attendance_id': attendance_id})
    context = {'members_with_status': members_with_status, 'search_query': search_query}
    return render(request, 'members/attendance.html', context)

# --- VISTA PARA LA SUB-PESTAÑA "HISTORIAL POR DÍA" ---
@login_required
def attendance_history_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    
    selected_date_str = request.GET.get('date', date.today().isoformat())
    selected_date = date.fromisoformat(selected_date_str)
    attendances = Attendance.objects.filter(
        member__gym=current_gym,
        check_in_time__date=selected_date
    ).order_by('check_in_time')
    context = {'attendances': attendances, 'selected_date': selected_date}
    return render(request, 'members/attendance_history.html', context)