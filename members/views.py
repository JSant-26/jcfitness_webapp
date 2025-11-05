# members/views.py

from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Member
from .forms import MemberForm

# MIXIN DE SEGURIDAD: Para asegurarnos de que un usuario solo pueda editar/eliminar SUS PROPIOS miembros.
class MemberOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        member = self.get_object()
        return self.request.user.profile.gym == member.gym

# --- VISTA DE LISTA (Read) ---
@login_required
def member_list_view(request):
    try:
        current_gym = request.user.profile.gym
        members_for_this_gym = Member.objects.filter(gym=current_gym).order_by('name')
    except AttributeError: # Si es superusuario
        members_for_this_gym = Member.objects.all().order_by('name')

    context = {'members': members_for_this_gym}
    return render(request, 'members/member_list.html', context)

# --- VISTA DE AÑADIR (Create) ---
@login_required
def member_add_view(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            new_member = form.save(commit=False)
            new_member.gym = request.user.profile.gym # Asignación automática del gym
            new_member.save()
            return redirect('member-list')
    else:
        form = MemberForm()

    context = {'form': form, 'title': 'Añadir Nuevo Miembro'}
    return render(request, 'members/member_form.html', context)

# --- VISTA DE EDITAR (Update) ---
class MemberUpdateView(LoginRequiredMixin, MemberOwnerMixin, UpdateView):
    model = Member
    form_class = MemberForm
    template_name = 'members/member_form.html'
    success_url = reverse_lazy('member-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Editar Miembro'
        return context

# --- VISTA DE ELIMINAR (Delete) ---
class MemberDeleteView(LoginRequiredMixin, MemberOwnerMixin, DeleteView):
    model = Member
    template_name = 'members/member_confirm_delete.html'
    success_url = reverse_lazy('member-list')