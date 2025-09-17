from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Case
from .forms import CaseForm
from django.contrib import messages
from datetime import date

def home(request):
    return render(request, 'cases/home.html')

@login_required
def case_create(request):
    today = date.today()
    daily_count = Case.objects.filter(reporter=request.user, created_at__date=today).count()
    if daily_count >= 10:
        messages.error(request, 'Daily limit reached. Try again tomorrow.')
        return redirect('my_cases')
    if request.method == 'POST':
        form = CaseForm(request.POST, request.FILES)
        if form.is_valid():
            c = form.save(commit=False)
            c.reporter = request.user
            c.save()
            messages.success(request, f'Case submitted. Tracking ID: {c.tracking_id}')
            return render(request, 'cases/case_submitted.html', {'case': c})
    else:
        form = CaseForm()
    return render(request, 'cases/case_form.html', {'form': form})

@login_required
def my_cases(request):
    cases = Case.objects.filter(reporter=request.user).order_by('-created_at')
    return render(request, 'cases/my_cases.html', {'cases': cases})

def case_detail(request, pk):
    c = get_object_or_404(Case, pk=pk)
    if c.reporter != request.user and not request.user.is_staff:
        return render(request, 'cases/case_public_detail.html', {'case': c})
    return render(request, 'cases/case_detail.html', {'case': c})

@login_required
def case_edit(request, pk):
    c = get_object_or_404(Case, pk=pk, reporter=request.user)
    if c.status != 'New':
        messages.error(request, 'Cannot edit case once it is not New.')
        return redirect('my_cases')
    if request.method == 'POST':
        form = CaseForm(request.POST, request.FILES, instance=c)
        if form.is_valid():
            form.save()
            messages.success(request, 'Case updated.')
            return redirect('my_cases')
    else:
        form = CaseForm(instance=c)
    return render(request, 'cases/case_form.html', {'form': form, 'edit': True})

@login_required
def case_delete(request, pk):
    c = get_object_or_404(Case, pk=pk, reporter=request.user)
    if c.status != 'New':
        messages.error(request, 'Cannot delete case once it is not New.')
        return redirect('my_cases')
    if request.method == 'POST':
        c.delete()
        messages.success(request, 'Case deleted.')
        return redirect('my_cases')
    return render(request, 'cases/case_confirm_delete.html', {'case': c})

def track_case(request):
    case = None
    if request.method == 'POST':
        tid = request.POST.get('tracking_id','').strip()
        try:
            case = Case.objects.get(tracking_id=tid)
        except Case.DoesNotExist:
            case = None
    return render(request, 'cases/track.html', {'case': case})
