
import re
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import UserProfile


class UserRegistrationForm(forms.ModelForm):
    """
    Form for registering a new user with profile role selection and validation.
    """
    password = forms.CharField(
        widget=forms.PasswordInput,
        label="كلمة المرور"
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="تأكيد كلمة المرور"
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        initial='customer',
        label="نوع الحساب"
    )

    phone = forms.CharField(
        max_length=20,
        required=True,
        strip=True,
        label="رقم الهاتف",
        error_messages={
            'required': "رقم الهاتف مطلوب."
        }
    )

    location = forms.CharField(
        max_length=150,
        required=False,
        label="المحافظة / المنطقة"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        labels = {
            'username': 'اسم المستخدم',
            'email': 'البريد الإلكتروني',
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')

        if not re.match(r'^[\w.@+-]+$', username):
            raise ValidationError(
                "اسم المستخدم يجب أن يحتوي فقط على حروف إنجليزية، "
                "أرقام، والرموز المسموحة مثل @, ., +, -, _."
            )

        return username

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()

        if not phone:
            raise ValidationError("رقم الهاتف مطلوب.")

        return phone

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error(
                'confirm_password',
                "كلمتا المرور غير متطابقتان."
            )

        return cleaned_data
