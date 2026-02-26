from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('create/', views.create_event, name='create_event'),
    path('my-registrations/', views.my_registrations, name='my_registrations'),
    path('<int:event_id>/', views.event_detail, name='event_detail'),
    path('<int:event_id>/register/', views.quick_register, name='quick_register'),
    path('<int:event_id>/cancel/', views.cancel_registration, name='cancel_registration'),  # Өзгөртүлдү: event_cancel -> cancel_registration
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('events/search/', views.search_events, name='search_events'),
    path('events/<int:event_id>/edit/', views.edit_event, name='edit_event'),
    path('events/<int:event_id>/delete/', views.delete_event, name='delete_event'),
    path('testimonial/add/', views.add_testimonial, name='add_testimonial'),
    path('testimonials/manage/', views.manage_testimonials, name='manage_testimonials'),
]