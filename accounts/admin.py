from django.contrib import admin
from .models import Student, Certificate

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 
        'user', 
        'faculty', 
        'course', 
        'phone', 
        'level',          # Деңгээл
        'exp',             # Тажрыйба
        'telegram', 
        'instagram', 
        'youtube', 
        'whatsapp', 
        'is_top'           # ТОП студент
    )
    search_fields = ('full_name', 'user__username', 'faculty', 'phone', 'telegram', 'instagram')
    list_filter = ('faculty', 'course', 'is_top')
    
    fieldsets = (
        ('Негизги маалымат', {
            'fields': ('user', 'full_name', 'avatar', 'interests')
        }),
        ('Окуу жай', {
            'fields': ('faculty', 'course')
        }),
        ('Байланыш', {
            'fields': ('phone',)
        }),
        ('Социалдык тармактар', {
            'fields': (
                'telegram', 'instagram', 'whatsapp',
                'youtube', 'tiktok', 'facebook',
                'linkedin', 'github'
            ),
            'classes': ('wide',),
            'description': 'Социалдык тармактарга шилтемелерди жазыңыз'
        }),
        ('Системалык', {
            'fields': ('level', 'exp', 'is_top'),
            'classes': ('collapse',)
        }),
    )
    
    # Түздөн-түз өзгөртүүгө боло турган талаалар
    list_editable = ('faculty', 'course', 'phone', 'level', 'exp', 'is_top')
    
    list_per_page = 25
    
    # created_at жок болгондуктан, date_hierarchy өчүрүлдү
    # date_hierarchy = 'created_at'  # КОММЕНТАРИЙГЕ АЛЫНДЫ
    
    # Кошумча ыңгайлуулуктар
    save_on_top = True
    list_select_related = ('user',)
    
    def get_queryset(self, request):
        """Оптимизация үчүн"""
        return super().get_queryset(request).select_related('user')


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'organization', 'date', 'certificate_type')
    list_filter = ('certificate_type', 'date')
    search_fields = ('title', 'organization', 'student__full_name')
    date_hierarchy = 'date'  # Бул иштейт, себеби date талаасы бар
    
    list_per_page = 25
    save_on_top = True
    
    fieldsets = (
        ('Негизги маалымат', {
            'fields': ('student', 'title', 'organization', 'date')
        }),
        ('Кошумча', {
            'fields': ('certificate_type', 'file', 'description')
        }),
    )
    
    def get_queryset(self, request):
        """Оптимизация үчүн"""
        return super().get_queryset(request).select_related('student')