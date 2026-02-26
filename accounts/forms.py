from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import Student, Certificate  # <-- Certificate кошулду


# ──────────────────────────────
# Катталуу формасы
# ──────────────────────────────
class StudentRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label="Электрондук почта",
        error_messages={'required': 'Электрондук почта милдеттүү.'}
    )
    full_name = forms.CharField(
        label="Аты-жөнү",
        max_length=150,
        error_messages={'required': 'Аты-жөнүңүздү киргизиңиз.'}
    )
    faculty = forms.CharField(
        label="Факультет",
        error_messages={'required': 'Факультетти киргизиңиз.'}
    )
    course = forms.IntegerField(
        label="Курс",
        min_value=1, max_value=6,
        error_messages={'required': 'Курсуңузду киргизиңиз.'}
    )
    phone = forms.CharField(
        label="Телефон (+996...)",
        error_messages={'required': 'Телефон номериңизди киргизиңиз.'}
    )

    class Meta:
        model = User
        fields = (
            'username', 'email', 'password1', 'password2',
            'full_name', 'faculty', 'course', 'phone'
        )
        labels = {
            'username': 'Колдонуучу аты',
            'password1': 'Пароль',
            'password2': 'Парольди кайталоо',
        }
        help_texts = {
            'username': '',
            'password1': '',
            'password2': '',
        }


# ──────────────────────────────
# Профиль өзгөртүү формасы
# ──────────────────────────────
class ProfileEditForm(forms.ModelForm):
    email = forms.EmailField(
        required=False,
        label="Электрондук почта",
        widget=forms.EmailInput(attrs={'placeholder': 'email@example.com'})
    )

    class Meta:
        model = Student
        fields = [
            'full_name', 'faculty', 'course', 'phone', 'avatar',
            'telegram', 'instagram', 'linkedin', 'github', 'interests'
        ]
        labels = {
            'full_name': 'Аты-жөнү',
            'faculty':   'Факультет',
            'course':    'Курс',
            'phone':     'Телефон (+996...)',
            'avatar':    'Профил сүрөтү',
            'telegram':  'Telegram шилтемеси',
            'instagram': 'Instagram шилтемеси',
            'linkedin':  'LinkedIn шилтемеси',
            'github':    'GitHub шилтемеси',
            'interests': 'Кызыгуулар (үтүр менен)',
        }
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Аты-жөнүңүз'}),
            'faculty':   forms.TextInput(attrs={'placeholder': 'Факультетиңиз'}),
            'course':    forms.NumberInput(attrs={'min': 1, 'max': 6}),
            'phone':     forms.TextInput(attrs={'placeholder': '+996700123456'}),
        }


# ──────────────────────────────
# ГРАМОТА КОШУУ ФОРМАСЫ (ЖАҢЫ)
# ──────────────────────────────
class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ['title', 'organization', 'date', 'certificate_type', 'file', 'description']
        labels = {
            'title': 'Грамотанын аталышы',
            'organization': 'Берген уюм',
            'date': 'Берилген дата',
            'certificate_type': 'Тиби',
            'file': 'Файл (PDF/сүрөт)',
            'description': 'Кошумча маалымат',
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Кошумча маалымат (милдеттүү эмес)'}),
            'title': forms.TextInput(attrs={'placeholder': 'Мисалы: Хакатон 2024'}),
            'organization': forms.TextInput(attrs={'placeholder': 'Уюмдун аталышы'}),
        }
        help_texts = {
            'file': 'PDF же сүрөт форматында (JPG, PNG)',
        }


# ──────────────────────────────
# Re-export Django built-in для удобства
# ──────────────────────────────
KyPasswordChangeForm = PasswordChangeForm