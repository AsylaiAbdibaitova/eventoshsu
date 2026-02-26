from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


kg_phone_validator = RegexValidator(
    regex=r'^\+996(5[0-9]{2}|7[0-9]{2}|9[0-9]{2})\d{4,6}$',
    message="Телефон номери туура эмес. Формат: +996700123456"
)


class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student'
    )
    full_name = models.CharField(max_length=150, blank=True)
    faculty = models.CharField(max_length=150, blank=True)
    course = models.PositiveSmallIntegerField(null=True, blank=True)
    phone = models.CharField(
        max_length=13,
        validators=[kg_phone_validator],
        unique=True,
        null=True,
        blank=True
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True
    )
    # ЖАҢЫ ПОЛЯЛАР (Dashboard үчүн)
    level = models.PositiveIntegerField(default=1, verbose_name="Деңгээл")
    exp = models.PositiveIntegerField(default=0, verbose_name="Тажрыйба (XP)")
    is_top = models.BooleanField(default=False, verbose_name="ТОП СТУДЕНТ")
    
    # Социалдык тармактар (кошумча)
    telegram = models.URLField(blank=True, null=True, verbose_name="Telegram")
    instagram = models.URLField(blank=True, null=True, verbose_name="Instagram")
    linkedin = models.URLField(blank=True, null=True, verbose_name="LinkedIn")
    github = models.URLField(blank=True, null=True, verbose_name="GitHub")
    
    # ЖАҢЫ: Facebook, YouTube, TikTok, WhatsApp
    facebook = models.URLField(blank=True, null=True, verbose_name="Facebook")
    youtube = models.URLField(blank=True, null=True, verbose_name="YouTube")
    tiktok = models.URLField(blank=True, null=True, verbose_name="TikTok")
    whatsapp = models.CharField(
        max_length=20, 
        blank=True, 
        null=True, 
        verbose_name="WhatsApp",
        help_text="Мисалы: +996700123456"
    )
    
    # Кызыгуулар (тегделер сыяктуу)
    interests = models.CharField(max_length=255, blank=True, null=True, help_text="Үтүр менен бөлүңүз")

    # УБАКЫТ ТАЛААЛАРЫ (ОҢДОЛДУ)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Түзүлгөн убакыт")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Өзгөртүлгөн убакыт")  # ЖАҢЫ!

    @property
    def interests_list(self):
        """Кызыгууларды список кылып берүү"""
        if self.interests:
            return [{"name": i.strip(), "icon": "tag"} for i in self.interests.split(',')]
        return []

    @property
    def profile_completion(self):
        """Профиль канча пайызга толтурулганын эсептөө"""
        fields = [self.full_name, self.faculty, self.course, self.phone, self.avatar]
        filled = [f for f in fields if f]
        return int((len(filled) / len(fields)) * 100) if fields else 0
    
    @property
    def social_media_count(self):
        """Канча социалдык тармак кошулганын эсептөө"""
        social_fields = [
            self.telegram, self.instagram, self.linkedin, self.github,
            self.facebook, self.youtube, self.tiktok, self.whatsapp
        ]
        return len([s for s in social_fields if s])

    def __str__(self):
        return self.full_name or self.user.username
    
    class Meta:
        verbose_name = "Студент"
        verbose_name_plural = "Студенттер"
        ordering = ['-created_at']


class Certificate(models.Model):
    CERTIFICATE_TYPES = [
        ('certificate', 'Сертификат'),
        ('diploma', 'Диплом'),
        ('gramota', 'Грамота'),
        ('thanks', 'Ыраазычылык кат'),
    ]
    
    student = models.ForeignKey(
        Student, 
        on_delete=models.CASCADE, 
        related_name='certificates',
        verbose_name="Студент"
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Грамотанын аталышы"
    )
    organization = models.CharField(
        max_length=200,
        verbose_name="Берген уюм"
    )
    date = models.DateField(
        verbose_name="Берилген дата"
    )
    certificate_type = models.CharField(
        max_length=20,
        choices=CERTIFICATE_TYPES,
        default='certificate',
        verbose_name="Тиби"
    )
    file = models.FileField(
        upload_to='certificates/',
        verbose_name="Файл"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Кошумча маалымат"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Кошулган убакыт"
    )

    class Meta:
        verbose_name = "Грамота"
        verbose_name_plural = "Грамоталар"
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.student.full_name}"