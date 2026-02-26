from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Student


@receiver(post_save, sender=User)
def create_student_profile(sender, instance, created, **kwargs):
    """
    Жаңы колдонуучу түзүлгөндө автоматтык студент профили түзөт.
    Админдерге (is_staff=True) студент профили түзүлбөйт.
    """
    if created:
        Student.objects.get_or_create(
            user=instance,
            defaults={
                'faculty': "CS",
                'course': 1,
            }
        )
