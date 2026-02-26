from django.db import models
from accounts.models import Student
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Event(models.Model):
    # Категория үчүн тандоолор
    CATEGORY_CHOICES = [
        ('conference', 'Конференция'),
        ('seminar', 'Семинар'),
        ('workshop', 'Мастер-класс'),
        ('hackathon', 'Хакатон'),
        ('sport', 'Спорт'),
        ('cultural', 'Маданий'),
        ('career', 'Карьера'),
        ('science', 'Илимий'),
        ('other', 'Башка'),
    ]
    
    FORMAT_CHOICES = [
        ('online', 'Онлайн'),
        ('offline', 'Оффлайн'),
        ('hybrid', 'Гибрид'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Долбоор'),
        ('published', 'Жарыяланган'),
        ('cancelled', 'Жокко чыгарылган'),
    ]
    
    # Негизги маалыматтар
    title = models.CharField(max_length=200, verbose_name="Аталышы")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="URL шилтеме")
    description = models.TextField(verbose_name="Сүрөттөмө")
    short_description = models.CharField(max_length=300, blank=True, verbose_name="Кыскача сүрөттөмө")
    
    # Убакыт жана жайгашкан жери
    date = models.DateTimeField(verbose_name="Өткөрүлүү убактысы")
    end_date = models.DateTimeField(blank=True, null=True, verbose_name="Аяктоо убактысы")
    location = models.CharField(max_length=200, verbose_name="Жайгашкан жери")
    address = models.CharField(max_length=300, blank=True, verbose_name="Дареги")
    map_link = models.URLField(blank=True, verbose_name="Карта шилтемеси")
    online_link = models.URLField(blank=True, verbose_name="Онлайн шилтеме")
    
    # Сүрөт жана медиа
    image = models.ImageField(
        upload_to='events/images/', 
        blank=True, 
        null=True,
        verbose_name="Сүрөт"
    )
    banner_image = models.ImageField(
        upload_to='events/banners/', 
        blank=True, 
        null=True,
        verbose_name="Баннер"
    )
    
    # Уюштуруучу маалыматтары
    organizer = models.CharField(max_length=100, blank=True, verbose_name="Уюштуруучу")
    organizer_contact = models.CharField(max_length=100, blank=True, verbose_name="Байланыш")
    organizer_email = models.EmailField(blank=True, verbose_name="Уюштуруучунун почтасы")
    organizer_phone = models.CharField(max_length=20, blank=True, verbose_name="Уюштуруучунун телефони")
    
    # Катышуучулар жана орундар
    capacity = models.PositiveIntegerField(
        default=0,
        help_text="Катышуучулардын максималдуу саны (0 = чексиз)",
        verbose_name="Орундар саны"
    )
    min_participants = models.PositiveIntegerField(
        default=1,
        verbose_name="Минималдуу катышуучулар"
    )
    waiting_list_enabled = models.BooleanField(default=False, verbose_name="Күтүү тизмеси")
    
    # Категория жана формат
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default='other',
        verbose_name="Категория"
    )
    format = models.CharField(
        max_length=20, 
        choices=FORMAT_CHOICES, 
        default='offline',
        verbose_name="Формат"
    )
    
    # Статус жана активдүүлүк
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name="Статус"
    )
    is_active = models.BooleanField(default=True, verbose_name="Активдүү")
    is_featured = models.BooleanField(default=False, verbose_name="Өзгөчө")
    is_archived = models.BooleanField(default=False, verbose_name="Архивделген")
    
    # Кошумча маалыматтар
    additional_info = models.TextField(blank=True, verbose_name="Кошумча маалымат")
    requirements = models.TextField(blank=True, verbose_name="Талаптар")
    materials_link = models.URLField(blank=True, verbose_name="Материалдар шилтемеси")
    program = models.TextField(blank=True, verbose_name="Иш-чара программасы")
    speakers = models.TextField(blank=True, verbose_name="Спикерлер")
    
    # Тегделер
    tags = models.CharField(
        max_length=200, 
        blank=True, 
        help_text="Үтүр менен бөлүңүз (мис: илим,технология,спорт)",
        verbose_name="Тегделер"
    )
    
    # ЖАҢЫ: Иш-чаранын жобосу (PDF файл)
    regulation_file = models.FileField(
        upload_to='event_regulations/',
        blank=True,
        null=True,
        verbose_name="Иш-чаранын жобосу",
        help_text="PDF форматында жүктөңүз (админ гана киргизе алат)"
    )
    
    # Статистика
    views_count = models.PositiveIntegerField(default=0, verbose_name="Көрүүлөр саны")
    likes_count = models.PositiveIntegerField(default=0, verbose_name="Лайктар")
    
    # Убакыт белгилери
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Түзүлгөн убакыт")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Өзгөртүлгөн убакыт")
    published_at = models.DateTimeField(blank=True, null=True, verbose_name="Жарыяланган убакыт")

    class Meta:
        verbose_name = "Иш-чара"
        verbose_name_plural = "Иш-чаралар"
        ordering = ['-date']
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['status']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.title} ({self.date.strftime('%d.%m.%Y')})"

    def save(self, *args, **kwargs):
        # Slug түзүү (эгер жок болсо)
        if not self.slug and self.title:
            from django.utils.text import slugify
            self.slug = slugify(self.title)
            # Уникалдуулукту текшерүү
            original_slug = self.slug
            counter = 1
            while Event.objects.filter(slug=self.slug).exclude(id=self.id).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        
        # Жарыяланган убакытты белгилөө
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        
        super().save(*args, **kwargs)

    # Катышуучулар менен иштөө
    @property
    def participants_count(self):
        """Катышуучулардын саны"""
        return self.registrations.count()

    @property
    def spots_left(self):
        """Калган орундар"""
        if self.capacity == 0:
            return None  # Чексиз
        return max(0, self.capacity - self.participants_count)

    @property
    def is_full(self):
        """Орун бүткөнбү?"""
        if self.capacity == 0:
            return False
        return self.participants_count >= self.capacity
    
    @property
    def registration_percentage(self):
        """Катталуу пайызы"""
        if self.capacity == 0:
            return 0
        return int((self.participants_count / self.capacity) * 100) if self.capacity > 0 else 0
    
    # Тегделер менен иштөө
    @property
    def tags_list(self):
        """Тегделерди список кылып берүү"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',')]
        return []
    
    # Убакыт боюнча текшерүүлөр
    @property
    def is_upcoming(self):
        """Алдыдагы иш-чарабы?"""
        return self.date > timezone.now()
    
    @property
    def is_past(self):
        """Өткөн иш-чарабы?"""
        return self.date < timezone.now()
    
    @property
    def is_ongoing(self):
        """Азыркы учурда өтүп жатабы?"""
        now = timezone.now()
        if self.end_date:
            return self.date <= now <= self.end_date
        return False
    
    @property
    def duration_hours(self):
        """Узактыгы (саат менен)"""
        if self.end_date:
            delta = self.end_date - self.date
            return delta.total_seconds() / 3600
        return 2  # демейки 2 саат
    
    # Статустун тексти
    @property
    def status_display(self):
        """Статустун тексти"""
        if self.is_ongoing:
            return "Өтүп жатат"
        elif self.is_past:
            return "Өткөн"
        elif self.is_full:
            return "Орун бүткөн"
        elif self.is_upcoming:
            return "Алдыда"
        return self.get_status_display()
    
    # Убакыт форматтары
    @property
    def date_formatted(self):
        """Кооз форматталган убакыт"""
        return self.date.strftime("%d %B %Y, %H:%M")
    
    @property
    def short_date(self):
        """Кыска убакыт форматы"""
        return self.date.strftime("%d.%m.%Y")
    
    @property
    def time_only(self):
        """Саат жана мүнөт"""
        return self.date.strftime("%H:%M")
    
    # Статистиканы жаңыртуу
    def increment_views(self):
        """Көрүүлөрдү көбөйтүү"""
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    def increment_likes(self):
        """Лайктарды көбөйтүү"""
        self.likes_count += 1
        self.save(update_fields=['likes_count'])
    
    # Архивге жылдыруу
    def archive(self):
        """Иш-чараны архивге жылдыруу"""
        self.is_archived = True
        self.is_active = False
        self.save()
    
    def unarchive(self):
        """Архивден чыгаруу"""
        self.is_archived = False
        self.is_active = True
        self.save()
    
    # Класс методдору
    @classmethod
    def get_upcoming_events(cls):
        """Алдыдагы иш-чаралар"""
        return cls.objects.filter(
            date__gte=timezone.now(),
            is_active=True,
            status='published'
        ).order_by('date')
    
    @classmethod
    def get_past_events(cls):
        """Өткөн иш-чаралар"""
        return cls.objects.filter(
            date__lt=timezone.now(),
            status='published'
        ).order_by('-date')
    
    @classmethod
    def get_featured_events(cls):
        """Өзгөчө иш-чаралар"""
        return cls.objects.filter(
            is_featured=True,
            is_active=True,
            status='published'
        ).order_by('-date')
    
    @classmethod
    def get_events_by_category(cls, category):
        """Категория боюнча иш-чаралар"""
        return cls.objects.filter(
            category=category,
            is_active=True,
            status='published'
        ).order_by('-date')
    
    @classmethod
    def search_events(cls, query):
        """Иш-чараларды издөө"""
        return cls.objects.filter(
            models.Q(title__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(location__icontains=query) |
            models.Q(tags__icontains=query)
        ).filter(is_active=True, status='published')


class Testimonial(models.Model):
    """Студенттердин пикирлери"""
    student = models.ForeignKey(
        Student, 
        on_delete=models.CASCADE, 
        related_name='testimonials',
        verbose_name="Студент"
    )
    text = models.TextField(verbose_name="Пикир")
    rating = models.PositiveIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Баасы"
    )
    is_active = models.BooleanField(default=True, verbose_name="Активдүү")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Түзүлгөн убакыт")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Өзгөртүлгөн убакыт")
    
    class Meta:
        verbose_name = "Пикир"
        verbose_name_plural = "Пикирлер"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.full_name} - {self.rating}⭐"
    
    @property
    def text_preview(self):
        """Пикирдин кыскача көрүнүшү"""
        return self.text[:50] + '...' if len(self.text) > 50 else self.text
    
    @classmethod
    def get_active_testimonials(cls, limit=6):
        """Активдүү пикирлерди алуу"""
        return cls.objects.filter(is_active=True).select_related('student')[:limit]