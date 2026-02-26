from django.contrib import admin
from .models import Event, Testimonial
from django.utils.html import format_html

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'location', 'created_at', 'image_preview', 'has_regulation', 'regulation_link')
    list_filter = ('category', 'format', 'date', 'is_active', 'status')
    search_fields = ('title', 'description', 'location')
    
    fieldsets = (
        ('Негизги маалымат', {
            'fields': ('title', 'slug', 'description', 'short_description', 'image', 'banner_image')
        }),
        ('Категория жана формат', {
            'fields': ('category', 'format', 'tags')
        }),
        ('Убакыт жана жайгашкан жери', {
            'fields': ('date', 'end_date', 'location', 'address', 'map_link', 'online_link')
        }),
        ('Уюштуруучу', {
            'fields': ('organizer', 'organizer_contact', 'organizer_email', 'organizer_phone')
        }),
        ('Катышуучулар', {
            'fields': ('capacity', 'min_participants', 'waiting_list_enabled')
        }),
        ('Кошумча маалымат', {
            'fields': ('additional_info', 'requirements', 'program', 'speakers')
        }),
        ('Жобо', {  # ЖАҢЫ БӨЛҮМ
            'fields': ('regulation_file',),
            'classes': ('wide',),
            'description': 'Иш-чаранын жобосун PDF форматында жүктөңүз'
        }),
        ('Материалдар', {
            'fields': ('materials_link',)
        }),
        ('Статус жана статистика', {
            'fields': ('status', 'is_active', 'is_featured', 'is_archived', 'views_count', 'likes_count')
        }),
    )
    
    readonly_fields = ('views_count', 'likes_count', 'slug', 'created_at', 'updated_at', 'published_at', 'image_preview')
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" style="border-radius: 8px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Сүрөт"
    
    def has_regulation(self, obj):
        return obj.regulation_file is not None
    has_regulation.boolean = True
    has_regulation.short_description = 'Жобо барбы'
    
    def regulation_link(self, obj):
        if obj.regulation_file:
            return format_html(
                '<a href="{}" target="_blank" style="background: #dc3545; color: white; padding: 3px 8px; border-radius: 5px; text-decoration: none;">📄 PDF</a>',
                obj.regulation_file.url
            )
        return "—"
    regulation_link.short_description = "Жобо"


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('student', 'rating', 'text_preview', 'is_active', 'created_at')
    list_filter = ('rating', 'is_active', 'created_at')
    search_fields = ('student__full_name', 'text')
    list_editable = ('is_active',)
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = "Пикир"