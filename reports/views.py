# reports/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.db import connection
from datetime import date, timedelta
from decimal import Decimal
from collections import Counter # ¡Nueva importación para contar fácilmente!

# Importamos los modelos que necesitamos de las otras apps
from members.models import Attendance, Payment
from finances.models import Expense, TrainerPayment
# ¡Importamos la función de cálculo de membresías que ya tenemos!
from members.views import _calculate_memberships

@login_required
def attendance_reports_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    try:
        period_days = int(request.GET.get('period', 7))
    except ValueError:
        period_days = 7
    end_date = date.today()
    start_date = end_date - timedelta(days=period_days - 1)
    attendances_in_period = Attendance.objects.filter(
        member__gym=current_gym,
        check_in_time__date__range=[start_date, end_date]
    )
    daily_counts = attendances_in_period.values('check_in_time__date').annotate(
        count=Count('id')
    ).order_by('check_in_time__date')
    counts_dict = {item['check_in_time__date'].strftime('%d %b'): item['count'] for item in daily_counts}
    trend_labels = []
    trend_data = []
    for i in range(period_days):
        day = start_date + timedelta(days=i)
        day_label = day.strftime('%d %b')
        trend_labels.append(day_label)
        trend_data.append(counts_dict.get(day_label, 0))
    top_members_data = attendances_in_period.values(
        'member__name', 'member__lastname'
    ).annotate(
        attendance_count=Count('member_id')
    ).order_by('-attendance_count')[:10]
    context = {
        'period': str(period_days),
        'trend_labels': trend_labels,
        'trend_data': trend_data,
        'top_members': top_members_data,
    }
    return render(request, 'reports/attendance_reports.html', context)

@login_required
def finance_reports_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    try:
        period_days = int(request.GET.get('period', 30))
    except ValueError:
        period_days = 30
    end_date = date.today()
    start_date = end_date - timedelta(days=period_days - 1)
    trend_labels = []
    earnings_data = []
    expenses_data = []
    with connection.cursor() as cursor:
        cursor.callproc('GetFinancialTrend', [current_gym.id, start_date, end_date])
        for row in cursor.fetchall():
            trend_labels.append(row[0].strftime('%d %b'))
            earnings_data.append(float(row[1]))
            expenses_data.append(float(row[2]))
    payments_in_period = Payment.objects.filter(
        member__gym=current_gym,
        payment_date__date__range=[start_date, end_date]
    ).order_by('-payment_date')
    last_6_months = date.today() - timedelta(days=180)
    monthly_earnings_data = Payment.objects.filter(
        member__gym=current_gym,
        payment_date__date__gte=last_6_months
    ).extra(
        select={'month': "DATE_FORMAT(payment_date, '%%Y-%%m')"}
    ).values('month').annotate(total=Sum('amount')).order_by('month')
    monthly_labels = [item['month'] for item in monthly_earnings_data]
    monthly_data = [float(item['total']) for item in monthly_earnings_data]
    context = {
        'period': str(period_days),
        'trend_labels': trend_labels,
        'earnings_data': earnings_data,
        'expenses_data': expenses_data,
        'payments_in_period': payments_in_period,
        'monthly_labels': monthly_labels,
        'monthly_data': monthly_data,
    }
    return render(request, 'reports/finance_reports.html', context)

@login_required
def expense_reports_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    try:
        period_days = int(request.GET.get('period', 30))
    except ValueError:
        period_days = 30
    end_date = date.today()
    start_date = end_date - timedelta(days=period_days - 1)
    manual_expenses = Expense.objects.filter(
        gym=current_gym,
        expense_date__range=[start_date, end_date]
    ).values('expense_type__name').annotate(total=Sum('amount'))
    trainer_payments_total = TrainerPayment.objects.filter(
        trainer__gym=current_gym,
        payment_date__range=[start_date, end_date]
    ).aggregate(total=Sum('amount'))['total'] or 0
    summary_data = list(manual_expenses)
    if trainer_payments_total > 0:
        summary_data.append({
            'expense_type__name': 'Pagos a Entrenadores',
            'total': trainer_payments_total
        })
    chart_labels = [item['expense_type__name'] for item in summary_data]
    chart_data = [float(item['total']) for item in summary_data]
    context = {
        'period': str(period_days),
        'summary_data': summary_data,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'reports/expense_reports.html', context)

# --- ¡NUEVA VISTA PARA ESTADÍSTICAS DE MEMBRESÍAS! ---
@login_required
def membership_reports_view(request):
    try:
        current_gym = request.user.profile.gym
    except (AttributeError, TypeError):
        return redirect('dashboard')
    
    # Reutilizamos nuestra función de cálculo, no reinventamos la rueda
    all_memberships = _calculate_memberships(current_gym)
    
    # Filtramos solo las que están activas
    active_memberships = [m for m in all_memberships if m['days_left'] >= 0]

    # Contamos cuántas hay de cada tipo
    # Counter({'Mensual': 5, 'Semanal': 2})
    type_counts = Counter(m['last_payment_type'] for m in active_memberships)

    # Preparamos los datos para la tabla y el gráfico
    summary_data = [{'type': name, 'count': count} for name, count in type_counts.items()]
    chart_labels = [item['type'] for item in summary_data]
    chart_data = [item['count'] for item in summary_data]

    # El período no aplica aquí, pero lo pasamos para que la plantilla base no falle
    period_days = int(request.GET.get('period', 7))

    context = {
        'period': str(period_days),
        'summary_data': summary_data,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'reports/membership_reports.html', context)