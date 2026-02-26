from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Count, Q
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Event, Testimonial  # Testimonial моделин коштук
from registrations.models import Registration
from accounts.models import Student
from .forms import EventForm

# --------------------------
# Башкы бет (root URL)
# --------------------------
def home(request):
    now = timezone.now()

    # Активдүү иш-чаралар (катталгандардын саны менен)
    active_events = Event.objects.filter(date__gte=now).annotate(
        registered_count=Count('registrations')
    ).order_by('date')[:6]  # 6 менен чектейбиз

    # Архивдик иш-чаралар
    archived_events = Event.objects.filter(date__lt=now).order_by('-date')[:6]

    # Активдүү пикирлер (студенттердин чыныгы пикирлери)
    testimonials = Testimonial.objects.filter(
        is_active=True
    ).select_related('student').order_by('-created_at')[:3]

    # Колдонуучу кирген болсо, активдүү иш-чаралар үчүн катталган иш-чараларын алуу
    registered_event_ids = []
    if request.user.is_authenticated:
        try:
            student = request.user.student
            registered_event_ids = Registration.objects.filter(
                student=student, event__date__gte=now
            ).values_list('event_id', flat=True)
        except Student.DoesNotExist:
            pass

    # Stats
    total_events = Event.objects.count()
    total_participants = Registration.objects.count()
    user_registered = 0
    if request.user.is_authenticated:
        try:
            student = request.user.student
            user_registered = Registration.objects.filter(student=student).count()
        except Student.DoesNotExist:
            pass

    context = {
        'active_events': active_events,
        'archived_events': archived_events,
        'testimonials': testimonials,  # Пикирлерди коштук
        'registered_event_ids': registered_event_ids,
        'total_events': total_events,
        'total_participants': total_participants,
        'user_registered': user_registered,
    }
    return render(request, 'events/home.html', context)

# --------------------------
# Иш-чаралардын тизмеси
# --------------------------
def event_list(request):
    # Бардык иш-чаралар (катталгандардын саны менен)
    events = Event.objects.annotate(
        registered_count=Count('registrations')
    ).order_by('-date')
    
    # Азыркы убакыт
    now = timezone.now()
    
    # Статистика
    total_events = events.count()
    upcoming_count = events.filter(date__gte=now).count()
    past_count = events.filter(date__lt=now).count()
    
    # Колдонуучунун катталуулары
    user_registered_events = []
    my_registrations_count = 0
    
    if request.user.is_authenticated:
        try:
            student = request.user.student
            # Колдонуучу катталган иш-чаралардын IDлери
            user_registered_events = Registration.objects.filter(
                student=student
            ).values_list('event_id', flat=True)
            
            # Менин катталууларымдын саны
            my_registrations_count = Registration.objects.filter(student=student).count()
        except Student.DoesNotExist:
            pass
    
    # Категориялар боюнча статистика
    categories = {
        'conference': events.filter(category='conference').count(),
        'seminar': events.filter(category='seminar').count(),
        'workshop': events.filter(category='workshop').count(),
        'hackathon': events.filter(category='hackathon').count(),
        'sport': events.filter(category='sport').count(),
        'cultural': events.filter(category='cultural').count(),
        'online': events.filter(format='online').count(),
    }
    
    context = {
        'events': events,
        'total_events': total_events,
        'upcoming_count': upcoming_count,
        'past_count': past_count,
        'my_registrations': my_registrations_count,
        'user_registered_events': user_registered_events,
        'now': now,
        'categories': categories,
    }
    return render(request, 'events/event_list.html', context)

# --------------------------
# Иш-чаранын деталдары
# --------------------------
@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    now = timezone.now()

    # Студент профили бар экенин текшерүү
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.warning(request, "Сиздин студент профилиңиз жок. Алгач катталыңыз.")
        return redirect('event_list')

    # Архивдик иш-чара болсо POST формасын көрсөтпөйбүз
    is_archived = event.date < now
    
    # Катталгандардын санын эсептөө
    event.registered_count = event.registrations.count()

    # Активдүү иш-чаралар үчүн катталуу текшерүү
    registration = None
    if not is_archived:
        registration = Registration.objects.filter(student=student, event=event).first()

        if request.method == 'POST':
            action = request.POST.get('action')
            if action == 'register' and registration is None:
                Registration.objects.create(student=student, event=event)
                messages.success(request, "Сиз ийгиликтүү катталдыңыз!")
                return redirect('event_detail', event_id=event.id)
            elif action == 'cancel' and registration is not None:
                registration.delete()
                messages.info(request, "Сиз катталышыңызды жокко чыгардыңыз.")
                return redirect('event_detail', event_id=event.id)

    registered = registration is not None
    
    # Окшош иш-чаралар
    related_events = Event.objects.filter(
        category=event.category
    ).exclude(id=event.id)[:3]

    return render(request, 'events/event_detail.html', {
        'event': event,
        'registered': registered,
        'archived': is_archived,
        'now': now,
        'related_events': related_events,
    })

# --------------------------
# Тез катталуу (AJAX)
# --------------------------
@login_required
def quick_register(request, event_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'POST сурамы талап кылынат'}, status=405)

    event = get_object_or_404(Event, id=event_id)
    now = timezone.now()

    if event.date < now:
        return JsonResponse({'success': False, 'message': 'Бул иш-чара аяктады'})

    try:
        student = request.user.student
    except Student.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Студент профили табылган жок'})

    if Registration.objects.filter(student=student, event=event).exists():
        return JsonResponse({'success': False, 'message': 'Сиз мурунтан катталгансыз'})

    Registration.objects.create(student=student, event=event)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': 'Катталуу ийгиликтүү!'})

    messages.success(request, 'Сиз ийгиликтүү катталдыңыз!')
    return redirect('home')

# --------------------------
# Иш-чара түзүү
# --------------------------
@login_required
def create_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save()
            messages.success(request, "Иш-чара ийгиликтүү түзүлдү!")
            return redirect('event_detail', event_id=event.id)
    else:
        form = EventForm()
    return render(request, 'events/create_event.html', {'form': form})

# --------------------------
# Иш-чараны редакциялоо
# --------------------------
@login_required
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Иш-чара ийгиликтүү жаңыртылды!")
            return redirect('event_detail', event_id=event.id)
    else:
        form = EventForm(instance=event)
    
    return render(request, 'events/edit_event.html', {'form': form, 'event': event})

# --------------------------
# Иш-чараны жок кылуу
# --------------------------
@login_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    if request.method == 'POST':
        event.delete()
        messages.success(request, "Иш-чара ийгиликтүү жок кылынды!")
        return redirect('event_list')
    
    return render(request, 'events/delete_event.html', {'event': event})

# --------------------------
# Менин катталууларым
# --------------------------
@login_required
def my_registrations(request):
    """Колдонуучунун бардык катталууларын көрсөтүү"""
    now = timezone.now()
    
    # Студент профилин текшерүү
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.warning(request, "Сиздин студент профилиңиз жок.")
        return redirect('home')
    
    # Бардык катталууларды алуу
    registrations = Registration.objects.filter(
        student=student
    ).select_related('event').order_by('-event__date')
    
    # Алдыдагы жана өткөн иш-чараларды бөлүү
    upcoming = registrations.filter(event__date__gte=now)
    past = registrations.filter(event__date__lt=now)
    
    context = {
        'registrations': registrations,
        'upcoming': upcoming,
        'upcoming_count': upcoming.count(),
        'past': past,
        'past_count': past.count(),
        'total_count': registrations.count(),
    }
    
    return render(request, 'events/my_registrations.html', context)

# --------------------------
# Катталууну кайтаруу (AJAX)
# --------------------------
@login_required
def cancel_registration(request, event_id):
    """Иш-чарадан катталууну кайтаруу (AJAX үчүн)"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'POST сурамы талап кылынат'}, status=405)
    
    try:
        student = request.user.student
        registration = Registration.objects.get(
            event_id=event_id, 
            student=student
        )
        registration.delete()
        
        # AJAX сурамы болсо JSON кайтаруу
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True, 
                'message': 'Катталуу ийгиликтүү кайтарылды'
            })
        
        messages.success(request, "Катталуу ийгиликтүү кайтарылды")
        return redirect('event_detail', event_id=event_id)
        
    except Registration.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Катталуу табылган жок'}, status=404)
    except Student.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Студент профили табылган жок'}, status=404)

# --------------------------
# Пикир калтыруу (Testimonial)
# --------------------------
@login_required
def add_testimonial(request):
    """Студент пикир калтыруу"""
    if request.method == 'POST':
        try:
            student = request.user.student
            text = request.POST.get('text')
            rating = request.POST.get('rating', 5)
            
            if not text:
                return JsonResponse({'success': False, 'message': 'Пикир жазыңыз'})
            
            testimonial = Testimonial.objects.create(
                student=student,
                text=text,
                rating=rating
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Пикириңиз үчүн рахмат!',
                'testimonial': {
                    'text': testimonial.text,
                    'student': student.full_name,
                    'rating': testimonial.rating
                }
            })
        except Student.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Студент профили табылган жок'})
    
    return render(request, 'events/add_testimonial.html')

# --------------------------
# Пикирлерди башкаруу (Admin үчүн)
# --------------------------
@login_required
def manage_testimonials(request):
    """Пикирлерди башкаруу (админ үчүн)"""
    if not request.user.is_staff:
        messages.error(request, "Бул баракчага кирүүгө укугуңуз жок")
        return redirect('home')
    
    testimonials = Testimonial.objects.all().select_related('student').order_by('-created_at')
    
    if request.method == 'POST':
        testimonial_id = request.POST.get('testimonial_id')
        action = request.POST.get('action')
        
        try:
            testimonial = Testimonial.objects.get(id=testimonial_id)
            if action == 'approve':
                testimonial.is_active = True
                testimonial.save()
                messages.success(request, "Пикир активдештирилди")
            elif action == 'reject':
                testimonial.is_active = False
                testimonial.save()
                messages.success(request, "Пикир бөгөттөлдү")
            elif action == 'delete':
                testimonial.delete()
                messages.success(request, "Пикир жок кылынды")
        except Testimonial.DoesNotExist:
            messages.error(request, "Пикир табылган жок")
        
        return redirect('manage_testimonials')
    
    context = {
        'testimonials': testimonials,
    }
    return render(request, 'events/manage_testimonials.html', context)

# --------------------------
# Жаңылыктарга катталуу (Newsletter)
# --------------------------
@csrf_exempt
def newsletter_subscribe(request):
    """Жаңылыктарга катталуу функциясы"""
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            # Бул жерде email'ди сактасаңыз болот
            # Мисалы: Newsletter.objects.create(email=email)
            return JsonResponse({'success': True, 'message': 'Катталуу ийгиликтүү!'})
    return JsonResponse({'success': False, 'message': 'Ката чыкты'})

# --------------------------
# Издөө функциясы
# --------------------------
def search_events(request):
    """Иш-чараларды издөө"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    format_type = request.GET.get('format', '')
    
    events = Event.objects.filter(is_active=True)
    
    if query:
        events = events.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(tags__icontains=query)
        )
    
    if category:
        events = events.filter(category=category)
    
    if format_type:
        events = events.filter(format=format_type)
    
    events = events.annotate(registered_count=Count('registrations')).order_by('-date')
    
    context = {
        'events': events,
        'query': query,
        'category': category,
        'format': format_type,
    }
    return render(request, 'events/search_results.html', context)