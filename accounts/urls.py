from django.urls import path
from . import views

urlpatterns = [
    path('register/',          views.register,               name='account_register'),
    path('login/',             views.user_login,             name='account_login'),
    path('logout/',            views.user_logout,            name='account_logout'),
    path('dashboard/',         views.dashboard,              name='dashboard'),
    path('profile/edit/',      views.profile_edit,           name='profile_edit'),
    path('password/change/',   views.change_password,        name='change_password'),
    path('cancel/<int:registration_id>//', views.cancel_registration, name='registration_cancel'),
    path('ticket/<int:registration_id>/qr/', views.download_ticket_qr, name='download_ticket_qr'),
    
    # ═══ ГРАМОТАЛАР ҮЧҮН ЖАҢЫ URL'ДЕР ═══
    path('certificates/add/',          views.add_certificate,         name='add_certificate'),
    path('certificates/',               views.certificate_list,        name='certificate_list'),
    path('certificates/<int:cert_id>/', views.certificate_detail,      name='certificate_detail'),
    path('certificates/<int:cert_id>/delete/', views.delete_certificate, name='delete_certificate'),
]