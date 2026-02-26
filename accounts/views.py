import io
import qrcode
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.http import HttpResponse
from .forms import StudentRegisterForm, ProfileEditForm, CertificateForm
from .models import Student, Certificate
from registrations.models import Registration


# ==========================
# Студент каттоо
# ==========================
def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            student = user.student
            student.full_name = form.cleaned_data['full_name']
            student.faculty   = form.cleaned_data['faculty']
            student.course    = form.cleaned_data['course']
            student.phone     = form.cleaned_data['phone']
            student.save()
            login(request, user)
            messages.success(request, "🎉 Каттоо ийгиликтүү аяктады! Кош келиңиз!")
            return redirect('dashboard')
        else:
            messages.error(request, "Ката кетти. Маалыматтарды текшерип, кайра аракет кылыңыз.")
    else:
        form = StudentRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


# ==========================
# Кирүү
# ==========================
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            messages.success(request, f"Салам, {user.username}! Кош келиңиз! 👋")
            return redirect(next_url)
        else:
            messages.error(request, "Логин же пароль туура эмес. Кайра аракет кылыңыз.")

    form = AuthenticationForm(request)
    return render(request, 'accounts/login.html', {'form': form})


# ==========================
# Чыгуу
# ==========================
def user_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, "Сиз чыктыңыз. Дагы кирүүнү күтөбүз! 👋")
    return redirect('account_login')


# ==========================
# Dashboard (БИР ГАНА ЖОЛУ)
# ==========================
@login_required
def dashboard(request):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.warning(request, "Сиздин студент профилиңиз жок.")
        return redirect('event_list')

    # Иш-чаралар
    registrations = Registration.objects.filter(
        student=student
    ).select_related('event').order_by('-registered_at')

    from django.utils import timezone
    now = timezone.now()
    upcoming = registrations.filter(event__date__gte=now)
    past     = registrations.filter(event__date__lt=now)

    # ГРАМОТАЛАР
    certificates = Certificate.objects.filter(student=student).order_by('-date')

    # Терминалга чыгаруу (текшерүү үчүн)
    print("Upcoming count:", upcoming.count())
    print("Past count:", past.count())
    print("Certificates count:", certificates.count())

    # Статистикалар (Dashboard үчүн)
    profile_completion = student.profile_completion
    
    # Жакында боло турган иш-чара (2 күн ичинде)
    from datetime import timedelta
    upcoming_soon = upcoming.filter(event__date__lte=now + timedelta(days=2))
    
    # XP жана Деңгээл
    next_level_exp = 1000
    exp_percent = int((student.exp / next_level_exp) * 100) if next_level_exp > 0 else 0

    return render(request, 'accounts/dashboard.html', {
        'student':        student,
        'registrations':  registrations,
        'upcoming':       upcoming,
        'past':           past,
        'total_reg':      registrations.count(),
        'upcoming_count': upcoming.count(),
        'past_count':     past.count(),
        'certificates':   certificates,
        'certificates_count': certificates.count(),
        'profile_completion': profile_completion,
        'upcoming_soon':      upcoming_soon,
        'exp_percent':        exp_percent,
        'next_level_exp':     next_level_exp,
        'achievements_count': certificates.count(), # Жөнөкөйлүк үчүн
        'today':              now.date(),
    })


# ==========================
# Профиль өзгөртүү
# ==========================
@login_required
def profile_edit(request):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            # Email өзгөртүү
            new_email = request.POST.get('email', '').strip()
            if new_email and new_email != request.user.email:
                request.user.email = new_email
                request.user.save()
            messages.success(request, "✅ Профиль ийгиликтүү жаңыртылды!")
            return redirect('dashboard')
        else:
            messages.error(request, "Маалыматтарды текшерип кайра аракет кылыңыз.")
    else:
        form = ProfileEditForm(instance=student,
                               initial={'email': request.user.email})

    return render(request, 'accounts/profile_edit.html', {
        'form':    form,
        'student': student,
    })


# ==========================
# Пароль өзгөртүү
# ==========================
@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "🔐 Паролыңыз ийгиликтүү өзгөртүлдү!")
            return redirect('dashboard')
        else:
            messages.error(request, "Ката кетти. Парольдарды текшериңиз.")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


# ==========================
# Катталууну жокко чыгаруу
# ==========================
@login_required
def cancel_registration(request, registration_id):
    if request.method != 'POST':
        return redirect('dashboard')

    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    reg = get_object_or_404(Registration, id=registration_id, student=student)
    event_title = reg.event.title
    reg.delete()
    messages.success(request, f'"{event_title}" иш-чарасынан катталуугуз жокко чыгарылды.')
    
    # Кайсы жерден келсе, ошол жерге кайтаруу
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('dashboard')


# ==========================
# QR код жүктөө
# ==========================
@login_required
def download_ticket_qr(request, registration_id):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    reg = get_object_or_404(Registration, id=registration_id, student=student)

    qr_data = (
        f"EVENTOSHSU TICKET\n"
        f"Иш-чара: {reg.event.title}\n"
        f"Студент: {student.full_name}\n"
        f"Датасы: {reg.event.date.strftime('%d.%m.%Y %H:%M')}\n"
        f"Орду: {reg.event.location}\n"
        f"Каттоо ID: #{reg.id}"
    )

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='image/png')
    response['Content-Disposition'] = (
        f'attachment; filename="ticket_{reg.id}_{student.full_name}.png"'
    )
    return response


# ==========================
# ГРАМОТА КОШУУ
# ==========================
@login_required
def add_certificate(request):
    """Жаңы грамота кошуу"""
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.error(request, "Студент профили табылган жок.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = CertificateForm(request.POST, request.FILES)
        if form.is_valid():
            certificate = form.save(commit=False)
            certificate.student = student
            certificate.save()
            messages.success(request, '✅ Грамота ийгиликтүү кошулду!')
            return redirect('dashboard')
        else:
            messages.error(request, '❌ Ката: Форманы туура толтуруңуз.')
    else:
        form = CertificateForm()

    return render(request, 'accounts/add_certificate.html', {'form': form})


# ==========================
# ГРАМОТАЛАР ТИЗМЕСИ
# ==========================
@login_required
def certificate_list(request):
    """Колдонуучунун бардык грамоталары"""
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    certificates = Certificate.objects.filter(student=student).order_by('-date', '-created_at')
    
    return render(request, 'accounts/certificate_list.html', {
        'certificates': certificates,
        'count': certificates.count(),
    })


# ==========================
# ГРАМОТА ДЕТАЛЫ
# ==========================
@login_required
def certificate_detail(request, cert_id):
    """Грамотанын деталдуу көрүнүшү"""
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    certificate = get_object_or_404(Certificate, id=cert_id, student=student)
    
    return render(request, 'accounts/certificate_detail.html', {
        'certificate': certificate
    })


# ==========================
# ГРАМОТА ӨЧҮРҮҮ
# ==========================
@login_required
def delete_certificate(request, cert_id):
    """Грамотаны өчүрүү"""
    try:
        student = request.user.student
    except Student.DoesNotExist:
        return redirect('dashboard')

    certificate = get_object_or_404(Certificate, id=cert_id, student=student)
    
    if request.method == 'POST':
        title = certificate.title
        certificate.delete()
        messages.success(request, f'🗑️ "{title}" грамотасы ийгиликтүү өчүрүлдү!')
        return redirect('certificate_list')
    
    return render(request, 'accounts/delete_certificate.html', {
        'certificate': certificate
    })