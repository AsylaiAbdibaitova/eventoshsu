from django.db import models
from accounts.models import Student
from events.models import Event

class Registration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Каттоо"
        verbose_name_plural = "Каттоолор"
        unique_together = [('student', 'event')]

    def __str__(self):
        return f"{self.student.full_name} -> {self.event.title}"
