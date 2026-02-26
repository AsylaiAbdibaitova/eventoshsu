from django.contrib import admin
from django.urls import path, include
from events import views  # home view үчүн
from django.conf import settings
from django.conf.urls.static import static  # <- бул керек

urlpatterns = [
    path('admin/', admin.site.urls),

    # Башкы бет
    path('', views.home, name='home'),

    # Иш-чаралардын башка view’лору
    path('events/', include('events.urls')),

    # Аккаунт: register/login/logout/dashboard
    path('accounts/', include('accounts.urls')),
]

# DEBUG режиминде media файлдарды көрсөтүү
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
