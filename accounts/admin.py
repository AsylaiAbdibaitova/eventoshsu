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
        'level',          # Кошулду
        'exp',             # Кошулду
        'telegram', 
        'instagram', 
        'youtube', 
        'whatsapp', 
        'is_top'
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
    
    # list_editable - түздөн-түз өзгөртүүгө боло турган талаалар
    # Бардык бул талаалар list_display тизмесинде болушу керек!
    list_editable = ('faculty', 'course', 'phone', 'level', 'exp', 'is_top')
    
    list_per_page = 25
    date_hierarchy = 'created_at'


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'organization', 'date', 'certificate_type')
    list_filter = ('certificate_type', 'date')
    search_fields = ('title', 'organization', 'student__full_name')
    date_hierarchy = 'date'